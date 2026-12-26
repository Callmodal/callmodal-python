"""Retries, backoff, and Retry-After handling of both clients (specs/26 §2.2, §9)."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from typing import Any

import httpx
import pytest
import respx

from callmodal import (
    APIConnectionError,
    APITimeoutError,
    AsyncCallModal,
    BadRequestError,
    CallModal,
    CallModalError,
    ConflictError,
    InternalServerError,
    NotFoundError,
    RateLimitError,
)
from callmodal._transport import (
    RetryPolicy,
    backoff_delay,
    retry_after_seconds,
    retry_delay,
    should_retry,
)


def _ok() -> httpx.Response:
    return httpx.Response(200, json={"status": "success"})


def _error(status: int, code: str = "SOMETHING", headers: dict[str, str] | None = None) -> httpx.Response:
    body = {"status": "error", "message": "nope", "errors": [{"error": code, "message": "nope"}]}
    return httpx.Response(status, json=body, headers=headers)


@pytest.mark.parametrize("status", [408, 429, 500, 502, 503, 504])
def test_retryable_status_is_retried_until_success(
    status: int, client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    route = api.get("/v1/thing").mock(side_effect=[_error(status), _error(status), _ok()])

    assert client.request("GET", "/v1/thing") == {"status": "success"}

    assert route.call_count == 3
    assert len(sleeps.delays) == 2


@pytest.mark.parametrize(
    ("status", "error_class"), [(400, BadRequestError), (404, NotFoundError), (409, ConflictError)]
)
def test_non_retryable_status_raises_after_one_attempt(
    status: int, error_class: type[Exception], client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    route = api.post("/v1/thing").mock(return_value=_error(status))

    with pytest.raises(error_class):
        client.request("POST", "/v1/thing", json={})

    assert route.call_count == 1
    assert sleeps.delays == []


def test_idempotency_in_progress_conflict_is_retried(
    client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    route = api.post("/v1/thing").mock(side_effect=[_error(409, "IDEMPOTENCY_IN_PROGRESS"), _ok()])

    client.request("POST", "/v1/thing", json={})

    assert route.call_count == 2


def test_retries_exhausted_raise_the_last_error(
    client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    route = api.get("/v1/thing").mock(return_value=_error(503))

    with pytest.raises(InternalServerError) as caught:
        client.request("GET", "/v1/thing")

    assert caught.value.status_code == 503
    assert route.call_count == 3  # first attempt + max_retries=2


def test_retry_after_seconds_is_honoured(client: CallModal, api: respx.MockRouter, sleeps: Any) -> None:
    api.get("/v1/thing").mock(side_effect=[_error(429, headers={"Retry-After": "3"}), _ok()])

    client.request("GET", "/v1/thing")

    assert sleeps.delays == [3.0]


@pytest.mark.parametrize("value", ["61", "3600", "inf", "nan", "Fri, 01 Jan 2100 00:00:00 GMT"])
def test_an_overlong_or_non_finite_retry_after_falls_back_to_the_backoff(
    value: str, client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    api.get("/v1/thing").mock(side_effect=[_error(429, headers={"Retry-After": value}), _ok()])

    client.request("GET", "/v1/thing")

    assert len(sleeps.delays) == 1
    assert 0.0 <= sleeps.delays[0] <= 0.5


def test_retry_after_http_date_is_honoured() -> None:
    now = datetime(2026, 12, 9, 12, 0, 0, tzinfo=timezone.utc)
    headers = {"retry-after": format_datetime(now + timedelta(seconds=7), usegmt=True)}

    assert retry_after_seconds(headers, now=now) == 7.0
    assert retry_after_seconds({"Retry-After": "Wed, 09 Dec 2026 11:59:00 GMT"}, now=now) == 0.0
    assert retry_after_seconds({"Retry-After": "soon"}, now=now) is None
    assert retry_after_seconds({}, now=now) is None


def test_rate_limit_without_retry_after_uses_backoff(
    client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    api.get("/v1/thing").mock(return_value=_error(429))

    with pytest.raises(RateLimitError):
        client.request("GET", "/v1/thing")

    assert len(sleeps.delays) == 2
    assert 0.0 <= sleeps.delays[0] <= 0.5
    assert 0.0 <= sleeps.delays[1] <= 1.0


def test_backoff_is_full_jitter_capped_at_eight_seconds() -> None:
    policy = RetryPolicy()
    rng = random.Random(1234)
    for attempt in range(10):
        bound = min(8.0, 0.5 * 2**attempt)
        samples = [backoff_delay(attempt, rng, policy) for _ in range(200)]
        assert all(0.0 <= sample <= bound for sample in samples)
        assert max(samples) > bound * 0.8  # jitter spreads over the whole window


def test_retry_delay_prefers_retry_after() -> None:
    rng = random.Random(1)
    assert retry_delay(0, {"Retry-After": "2"}, rng, RetryPolicy()) == 2.0
    assert 0.0 <= retry_delay(0, {}, rng, RetryPolicy()) <= 0.5


@pytest.mark.parametrize(
    ("status", "code", "expected"),
    [
        (408, None, True),
        (409, "IDEMPOTENCY_IN_PROGRESS", True),
        (409, "IDEMPOTENCY_KEY_REUSED", False),
        (409, None, False),
        (429, None, True),
        (500, None, True),
        (501, None, False),
        (502, None, True),
        (503, None, True),
        (504, None, True),
        (400, None, False),
        (401, None, False),
        (402, None, False),
        (403, None, False),
        (404, None, False),
    ],
)
def test_should_retry(status: int, code: str | None, expected: bool) -> None:
    assert should_retry(status, code) is expected


def test_max_retries_zero_makes_one_attempt(api: respx.MockRouter, sleeps: Any) -> None:
    route = api.get("/v1/thing").mock(return_value=_error(503))
    with (
        CallModal(api_key="k", base_url="https://api.test", max_retries=0, _sleep=sleeps) as sdk,
        pytest.raises(InternalServerError),
    ):
        sdk.request("GET", "/v1/thing")
    assert route.call_count == 1
    assert sleeps.delays == []


def test_negative_max_retries_is_rejected() -> None:
    with pytest.raises(ValueError, match="max_retries"):
        CallModal(api_key="k", max_retries=-1)


def test_connection_error_is_retried_then_raised(
    client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    route = api.get("/v1/thing").mock(side_effect=httpx.ConnectError("refused"))

    with pytest.raises(APIConnectionError) as caught:
        client.request("GET", "/v1/thing")

    assert not isinstance(caught.value, APITimeoutError)
    assert "refused" in str(caught.value)
    assert route.call_count == 3
    assert len(sleeps.delays) == 2


def test_connection_error_then_success(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/thing").mock(side_effect=[httpx.ReadError(""), _ok()])

    assert client.request("GET", "/v1/thing") == {"status": "success"}


def test_timeout_maps_to_api_timeout_error(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/thing").mock(side_effect=httpx.ReadTimeout("slow"))

    with pytest.raises(APITimeoutError):
        client.request("GET", "/v1/thing")


def test_sdk_errors_share_one_base(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/thing").mock(return_value=_error(404))
    with pytest.raises(CallModalError):
        client.request("GET", "/v1/thing")


async def test_async_retries_then_succeeds(
    aclient: AsyncCallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    route = api.get("/v1/thing").mock(
        side_effect=[_error(502), _error(429, headers={"Retry-After": "1"}), _ok()]
    )

    assert await aclient.request("GET", "/v1/thing") == {"status": "success"}

    assert route.call_count == 3
    assert len(sleeps.delays) == 2
    assert sleeps.delays[1] == 1.0


async def test_async_non_retryable_raises(aclient: AsyncCallModal, api: respx.MockRouter) -> None:
    route = api.delete("/v1/thing").mock(return_value=_error(404))

    with pytest.raises(NotFoundError):
        await aclient.request("DELETE", "/v1/thing")

    assert route.call_count == 1


async def test_async_connection_and_timeout_errors(aclient: AsyncCallModal, api: respx.MockRouter) -> None:
    api.get("/v1/down").mock(side_effect=httpx.ConnectError("refused"))
    api.get("/v1/slow").mock(side_effect=httpx.ConnectTimeout("slow"))

    with pytest.raises(APIConnectionError):
        await aclient.request("GET", "/v1/down")
    with pytest.raises(APITimeoutError):
        await aclient.request("GET", "/v1/slow")
