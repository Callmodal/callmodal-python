"""Typed SDK errors (specs/26 §2.2) parsed from both API error envelopes (specs/31 §1).

The legacy envelope is ``{"status": "error", "message": ..., "errors": [{"error", "message", "field"}]}``;
the envelope format is ``{"data": null, "errors": [...]}``. Both carry machine codes in ``errors[].error``.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from http import HTTPStatus
from typing import Any

__all__ = [
    "APIConnectionError",
    "APIStatusError",
    "APITimeoutError",
    "AuthenticationError",
    "BadRequestError",
    "CallModalError",
    "ConflictError",
    "InsufficientCreditsError",
    "InternalServerError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "WebhookVerificationError",
    "error_from_response",
]

_SERVER_ERROR_FLOOR = 500


class CallModalError(Exception):
    """Base class of every error the SDK raises."""


class APIConnectionError(CallModalError):
    """The request never produced an HTTP response (DNS, refused connection, dropped socket)."""

    def __init__(self, message: str = "Connection error.") -> None:
        super().__init__(message)
        self.message = message


class APITimeoutError(APIConnectionError):
    """The request timed out."""

    def __init__(self, message: str = "Request timed out.") -> None:
        super().__init__(message)


class WebhookVerificationError(CallModalError):
    """A webhook payload failed signature verification."""


class APIStatusError(CallModalError):
    """The API answered with a non-2xx status."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        code: str | None,
        request_id: str | None,
        body: Any,
        errors: list[dict[str, Any]],
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.request_id = request_id
        self.body = body
        self.errors = errors

    def __str__(self) -> str:
        code = f" {self.code}" if self.code else ""
        return f"{self.status_code}{code}: {self.message}"


class BadRequestError(APIStatusError):
    """HTTP 400."""


class AuthenticationError(APIStatusError):
    """HTTP 401."""


class InsufficientCreditsError(APIStatusError):
    """HTTP 402."""


class PermissionDeniedError(APIStatusError):
    """HTTP 403."""


class NotFoundError(APIStatusError):
    """HTTP 404."""


class ConflictError(APIStatusError):
    """HTTP 409."""


class RateLimitError(APIStatusError):
    """HTTP 429."""


class InternalServerError(APIStatusError):
    """HTTP 5xx."""


_STATUS_CLASSES: dict[int, type[APIStatusError]] = {
    400: BadRequestError,
    401: AuthenticationError,
    402: InsufficientCreditsError,
    403: PermissionDeniedError,
    404: NotFoundError,
    409: ConflictError,
    429: RateLimitError,
}


def _error_class(status: int) -> type[APIStatusError]:
    if status >= _SERVER_ERROR_FLOOR:
        return InternalServerError
    return _STATUS_CLASSES.get(status, APIStatusError)


def _decode(body: bytes) -> Any:
    if not body:
        return None
    try:
        return json.loads(body)
    except ValueError:
        return body.decode("utf-8", errors="replace")


def _error_items(body: Any) -> list[dict[str, Any]]:
    if not isinstance(body, dict):
        return []
    raw = body.get("errors")
    if not isinstance(raw, list):
        return []
    return [item for item in raw if isinstance(item, dict)]


def _reason(status: int) -> str:
    try:
        return HTTPStatus(status).phrase
    except ValueError:
        return f"HTTP {status}"


def _message(body: Any, errors: list[dict[str, Any]], status: int) -> str:
    if isinstance(body, dict) and isinstance(body.get("message"), str) and body["message"]:
        return str(body["message"])
    for item in errors:
        if isinstance(item.get("message"), str) and item["message"]:
            return str(item["message"])
    return _reason(status)


def _code(errors: list[dict[str, Any]]) -> str | None:
    for item in errors:
        if isinstance(item.get("error"), str):
            return str(item["error"])
    return None


def _request_id(body: Any, headers: Mapping[str, str]) -> str | None:
    if isinstance(body, dict) and isinstance(body.get("request_id"), str):
        return str(body["request_id"])
    for name, value in headers.items():
        if name.lower() == "x-request-id":
            return value
    return None


def error_from_response(status: int, headers: Mapping[str, str], body: bytes) -> APIStatusError:
    """The typed error of a non-2xx response; tolerates non-JSON bodies."""
    decoded = _decode(body)
    errors = _error_items(decoded)
    return _error_class(status)(
        _message(decoded, errors, status),
        status_code=status,
        code=_code(errors),
        request_id=_request_id(decoded, headers),
        body=decoded,
        errors=errors,
    )
