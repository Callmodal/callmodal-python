"""Idempotency keys, default headers, env defaults, response decoding (specs/26 §2.2)."""

from __future__ import annotations

import platform
import uuid
from typing import Any

import httpx
import pytest
import respx
from pydantic import BaseModel

from callmodal import AsyncCallModal, CallModal, CallModalError, __version__
from callmodal._client import DEFAULT_BASE_URL, unwrap_envelope


def _keys(route: respx.Route) -> list[str | None]:
    return [call.request.headers.get("Idempotency-Key") for call in route.calls]


def test_post_gets_one_uuid4_key_reused_on_every_retry(client: CallModal, api: respx.MockRouter) -> None:
    route = api.post("/v1/calls").mock(
        side_effect=[httpx.Response(503), httpx.Response(500), httpx.Response(200, json={"ok": True})]
    )

    client.request("POST", "/v1/calls", json={"phone_number": "+14155550123"})

    keys = _keys(route)
    assert len(keys) == 3
    assert keys[0] is not None
    assert len(set(keys)) == 1
    assert uuid.UUID(keys[0]).version == 4


def test_each_post_gets_a_fresh_key(client: CallModal, api: respx.MockRouter) -> None:
    route = api.post("/v1/calls").mock(return_value=httpx.Response(200, json={}))

    client.request("POST", "/v1/calls", json={})
    client.request("POST", "/v1/calls", json={})

    first, second = _keys(route)
    assert first != second


def test_explicit_key_is_passed_through(client: CallModal, api: respx.MockRouter) -> None:
    route = api.post("/v1/calls").mock(return_value=httpx.Response(200, json={}))
    api.patch("/v1/calls/x").mock(return_value=httpx.Response(200, json={}))

    client.request("POST", "/v1/calls", json={}, idempotency_key="my-key")
    client.request("PATCH", "/v1/calls/x", json={}, idempotency_key="patch-key")

    assert _keys(route) == ["my-key"]
    assert api.calls.last.request.headers["Idempotency-Key"] == "patch-key"


@pytest.mark.parametrize("method", ["GET", "DELETE", "PATCH", "PUT"])
def test_other_methods_carry_no_key(method: str, client: CallModal, api: respx.MockRouter) -> None:
    route = api.route(method=method, path="/v1/thing").mock(return_value=httpx.Response(204))

    assert client.request(method, "/v1/thing") is None

    assert _keys(route) == [None]


def test_default_headers(client: CallModal, api: respx.MockRouter) -> None:
    route = api.get("/v1/me").mock(return_value=httpx.Response(200, json={}))

    client.request("GET", "/v1/me", headers={"X-Extra": "1"})

    headers = route.calls.last.request.headers
    assert headers["Authorization"] == "Bearer cm_test_sdk"
    assert headers["User-Agent"] == f"callmodal-python/{__version__} python/{platform.python_version()}"
    assert headers["Accept"] == "application/json"
    assert headers["X-Extra"] == "1"
    assert "X-CM-Org-Id" not in headers


def test_org_id_sets_the_sub_account_header(api: respx.MockRouter) -> None:
    route = api.get("/v1/me").mock(return_value=httpx.Response(200, json={}))
    with CallModal(api_key="k", base_url="https://api.test", org_id="org_123") as sdk:
        sdk.request("GET", "/v1/me")
    assert route.calls.last.request.headers["X-CM-Org-Id"] == "org_123"


def test_none_query_params_are_dropped(client: CallModal, api: respx.MockRouter) -> None:
    route = api.get("/v1/calls").mock(return_value=httpx.Response(200, json={}))

    client.request("GET", "/v1/calls", params={"limit": 10, "batch_id": None})

    assert dict(route.calls.last.request.url.params) == {"limit": "10"}


def test_env_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CALLMODAL_API_KEY", "cm_live_env")
    monkeypatch.setenv("CALLMODAL_BASE_URL", "https://eu.callmodal.test/")
    with CallModal() as sdk:
        assert sdk.api_key == "cm_live_env"
        assert sdk.base_url == "https://eu.callmodal.test"
        assert repr(sdk) == "CallModal(base_url='https://eu.callmodal.test', org_id=None)"
    monkeypatch.delenv("CALLMODAL_BASE_URL")
    with CallModal() as sdk:
        assert sdk.base_url == DEFAULT_BASE_URL == "https://api.callmodal.com"


def test_missing_api_key_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CALLMODAL_API_KEY", raising=False)
    with pytest.raises(CallModalError, match="CALLMODAL_API_KEY"):
        CallModal()
    with pytest.raises(CallModalError):
        AsyncCallModal(api_key="")


def test_absolute_urls_are_kept(client: CallModal) -> None:
    with respx.mock(base_url="https://files.test") as files:
        route = files.get("/recording.mp3").mock(return_value=httpx.Response(200, content=b"ID3"))

        assert client.request("GET", "https://files.test/recording.mp3", cast_to=bytes) == b"ID3"

    assert route.called


class _Thing(BaseModel):
    name: str


def test_cast_to_variants(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/thing").mock(return_value=httpx.Response(200, json={"name": "a"}))
    api.get("/v1/text").mock(return_value=httpx.Response(200, text="WEBVTT"))

    assert client.request("GET", "/v1/thing", cast_to=_Thing) == _Thing(name="a")
    assert client.request("GET", "/v1/text", cast_to=str) == "WEBVTT"
    raw = client.request("GET", "/v1/text", cast_to=httpx.Response)
    assert isinstance(raw, httpx.Response)
    assert raw.text == "WEBVTT"
    assert client.request("GET", "/v1/thing", cast_to=dict) == {"name": "a"}


def test_multipart_upload_is_resent_on_retry(client: CallModal, api: respx.MockRouter) -> None:
    route = api.post("/v1/dnc/import").mock(side_effect=[httpx.Response(503), httpx.Response(200, json={})])

    client.request("POST", "/v1/dnc/import", files={"file": ("dnc.csv", b"+14155550123\n", "text/csv")})

    bodies = [call.request.content for call in route.calls]
    assert len(bodies) == 2
    assert b"+14155550123" in bodies[0]
    assert b"+14155550123" in bodies[1]


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ({"data": {"id": 1}, "errors": None}, {"id": 1}),
        ({"data": [1], "errors": None, "pagination": {"has_more": False}}, [1]),
        ({"status": "success", "data": {"id": 1}}, {"status": "success", "data": {"id": 1}}),
        ([1, 2], [1, 2]),
        (None, None),
    ],
)
def test_unwrap_envelope(body: Any, expected: Any) -> None:
    assert unwrap_envelope(body) == expected


def test_injected_http_client_is_not_closed(api: respx.MockRouter) -> None:
    http = httpx.Client()
    with CallModal(api_key="k", base_url="https://api.test", http_client=http):
        pass
    assert not http.is_closed
    http.close()


def test_owned_http_client_is_closed() -> None:
    sdk = CallModal(api_key="k")
    sdk.close()
    assert sdk._http.is_closed


async def test_async_post_key_is_stable_across_retries(
    aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/agents").mock(
        side_effect=[httpx.Response(504), httpx.Response(201, json={"data": {"id": "a"}, "errors": None})]
    )

    body = await aclient.request("POST", "/v1/agents", json={})

    assert unwrap_envelope(body) == {"id": "a"}
    first, second = _keys(route)
    assert first is not None
    assert first == second


async def test_async_injected_client_and_cast(api: respx.MockRouter) -> None:
    api.get("/v1/thing").mock(return_value=httpx.Response(200, json={"name": "b"}))
    http = httpx.AsyncClient()
    async with AsyncCallModal(api_key="k", base_url="https://api.test", http_client=http, org_id="o") as sdk:
        assert await sdk.request("GET", "/v1/thing", cast_to=_Thing) == _Thing(name="b")
    assert api.calls.last.request.headers["X-CM-Org-Id"] == "o"
    assert not http.is_closed
    await http.aclose()
