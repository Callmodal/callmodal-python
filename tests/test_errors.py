"""Typed errors for both error envelopes (specs/26 §2.2, specs/31 §1)."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
import respx

from callmodal import (
    APIStatusError,
    AuthenticationError,
    BadRequestError,
    CallModal,
    ConflictError,
    InsufficientCreditsError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
)
from callmodal._errors import error_from_response

STATUS_CLASSES = [
    (400, BadRequestError),
    (401, AuthenticationError),
    (402, InsufficientCreditsError),
    (403, PermissionDeniedError),
    (404, NotFoundError),
    (409, ConflictError),
    (429, RateLimitError),
    (500, InternalServerError),
    (503, InternalServerError),
    (418, APIStatusError),
    (422, APIStatusError),
]


def _legacy(code: str) -> dict[str, Any]:
    return {
        "status": "error",
        "message": "Top-level message",
        "errors": [{"error": code, "message": "Item message", "field": "phone_number"}],
        "request_id": "req_body",
    }


def _envelope(code: str) -> dict[str, Any]:
    return {"data": None, "errors": [{"error": code, "message": "Item message", "details": {"limit": 3}}]}


@pytest.mark.parametrize(("status", "error_class"), STATUS_CLASSES)
def test_legacy_envelope_maps_status_to_class(status: int, error_class: type[APIStatusError]) -> None:
    error = error_from_response(status, {}, json.dumps(_legacy("SOME_CODE")).encode())

    assert type(error) is error_class
    assert error.status_code == status
    assert error.code == "SOME_CODE"
    assert error.message == "Top-level message"
    assert error.request_id == "req_body"
    assert error.errors == [{"error": "SOME_CODE", "message": "Item message", "field": "phone_number"}]
    assert error.body["status"] == "error"
    assert str(error) == f"{status} SOME_CODE: Top-level message"


@pytest.mark.parametrize(("status", "error_class"), STATUS_CLASSES)
def test_data_null_envelope_maps_status_to_class(status: int, error_class: type[APIStatusError]) -> None:
    error = error_from_response(
        status, {"X-Request-Id": "req_header"}, json.dumps(_envelope("E_CODE")).encode()
    )

    assert type(error) is error_class
    assert error.code == "E_CODE"
    assert error.message == "Item message"
    assert error.request_id == "req_header"
    assert error.errors[0]["details"] == {"limit": 3}


def test_body_request_id_wins_over_header() -> None:
    error = error_from_response(
        400, {"x-request-id": "req_header"}, b'{"request_id": "req_body", "errors": []}'
    )
    assert error.request_id == "req_body"
    assert error.code is None
    assert error.message == "Bad Request"


def test_non_json_body_is_tolerated() -> None:
    error = error_from_response(502, {}, b"<html>Bad gateway</html>")

    assert isinstance(error, InternalServerError)
    assert error.body == "<html>Bad gateway</html>"
    assert error.code is None
    assert error.message == "Bad Gateway"
    assert error.errors == []
    assert error.request_id is None
    assert str(error) == "502: Bad Gateway"


def test_empty_body_and_unknown_status() -> None:
    error = error_from_response(599, {}, b"")

    assert isinstance(error, InternalServerError)
    assert error.body is None
    assert error.message == "HTTP 599"


def test_malformed_error_items_are_skipped() -> None:
    error = error_from_response(400, {}, b'{"errors": ["text", {"message": "m"}, {"error": "CODE"}]}')

    assert error.errors == [{"message": "m"}, {"error": "CODE"}]
    assert error.code == "CODE"
    assert error.message == "m"


def test_errors_that_are_not_a_list_are_ignored() -> None:
    error = error_from_response(400, {}, b'{"errors": {"error": "X"}, "message": ""}')
    assert error.errors == []
    assert error.message == "Bad Request"


def test_client_raises_the_typed_error(client: CallModal, api: respx.MockRouter) -> None:
    api.post("/v1/calls").mock(
        return_value=httpx.Response(402, json=_legacy("INSUFFICIENT_CREDITS"), headers={"X-Request-Id": "r1"})
    )

    with pytest.raises(InsufficientCreditsError) as caught:
        client.request("POST", "/v1/calls", json={})

    assert caught.value.code == "INSUFFICIENT_CREDITS"
    assert caught.value.request_id == "req_body"
