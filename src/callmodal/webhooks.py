"""Webhook signature verification and signing (specs/19 §8, specs/26 §2.2).

``X-CM-Signature: t=<unix>,v1=<hex HMAC-SHA256(secret, "<t>." + raw body)>[,v1=...]`` carries one ``v1``
per active secret during a rotation; any match is accepted when ``t`` is within ``tolerance_s`` of now.
Without it, the compat ``X-Webhook-Signature`` (hex HMAC-SHA256 of the raw body, no timestamp) is checked.
Always verify the raw bytes before parsing them. :func:`sign` produces the same headers for one secret
(`cm webhooks listen` re-signs forwarded events with it; tests can sign fixtures).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from collections.abc import Callable, Mapping
from typing import Any

from ._errors import WebhookVerificationError
from ._validation import validate_known_fields
from .models import BatchStatusWebhook, CallObject, EnvelopeEventWebhook, LiveEventWebhook

__all__ = [
    "COMPAT_SIGNATURE_HEADER",
    "DEFAULT_TOLERANCE_S",
    "SIGNATURE_HEADER",
    "TIMESTAMP_HEADER",
    "WebhookEvent",
    "WebhookVerificationError",
    "construct_event",
    "sign",
    "verify",
]

SIGNATURE_HEADER = "X-CM-Signature"
COMPAT_SIGNATURE_HEADER = "X-Webhook-Signature"
TIMESTAMP_HEADER = "X-CM-Timestamp"
DEFAULT_TOLERANCE_S = 300

WebhookEvent = EnvelopeEventWebhook | BatchStatusWebhook | LiveEventWebhook | CallObject


def _header(headers: Mapping[str, str], name: str) -> str | None:
    wanted = name.lower()
    return next((value for key, value in headers.items() if key.lower() == wanted), None)


def _hex_hmac(secret: str, message: bytes) -> str:
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def _parse_signature(value: str) -> tuple[int, list[str]]:
    timestamp: int | None = None
    signatures: list[str] = []
    for part in value.split(","):
        key, sep, item = part.strip().partition("=")
        if not sep:
            continue
        if key == "t":
            try:
                timestamp = int(item)
            except ValueError:
                timestamp = None
                break
        elif key == "v1" and item:
            signatures.append(item)
    if timestamp is None or not signatures:
        msg = f"Malformed {SIGNATURE_HEADER} header."
        raise WebhookVerificationError(msg)
    return timestamp, signatures


def _verify_signed(payload: bytes, value: str, secret: str, tolerance_s: int, now: float) -> None:
    timestamp, signatures = _parse_signature(value)
    if abs(now - timestamp) > tolerance_s:
        msg = "Webhook timestamp is outside the tolerance window."
        raise WebhookVerificationError(msg)
    expected = _hex_hmac(secret, f"{timestamp}.".encode() + payload)
    if not any(hmac.compare_digest(expected, candidate) for candidate in signatures):
        msg = "No webhook signature matches the payload."
        raise WebhookVerificationError(msg)


def _verify_compat(payload: bytes, value: str, secret: str) -> None:
    if not hmac.compare_digest(_hex_hmac(secret, payload), value.strip()):
        msg = "No webhook signature matches the payload."
        raise WebhookVerificationError(msg)


def sign(
    payload: bytes, secret: str, *, timestamp: int | None = None, now: Callable[[], float] = time.time
) -> dict[str, str]:
    """The signature headers a delivery of ``payload`` signed with ``secret`` at ``timestamp`` carries.

    ``X-CM-Timestamp``, ``X-CM-Signature`` (``t=<timestamp>,v1=<hex>``) and the compat
    ``X-Webhook-Signature``; ``timestamp`` defaults to ``now()`` in whole seconds.
    """
    at = int(now()) if timestamp is None else timestamp
    return {
        TIMESTAMP_HEADER: str(at),
        SIGNATURE_HEADER: f"t={at},v1={_hex_hmac(secret, f'{at}.'.encode() + payload)}",
        COMPAT_SIGNATURE_HEADER: _hex_hmac(secret, payload),
    }


def verify(
    payload: bytes,
    headers: Mapping[str, str],
    secret: str,
    tolerance_s: int = DEFAULT_TOLERANCE_S,
    *,
    now: Callable[[], float] = time.time,
) -> dict[str, Any]:
    """The parsed JSON body once its signature checks out; :class:`WebhookVerificationError` otherwise."""
    signed = _header(headers, SIGNATURE_HEADER)
    if signed is not None:
        _verify_signed(payload, signed, secret, tolerance_s, now())
    else:
        compat = _header(headers, COMPAT_SIGNATURE_HEADER)
        if compat is None:
            msg = f"Missing {SIGNATURE_HEADER} and {COMPAT_SIGNATURE_HEADER} headers."
            raise WebhookVerificationError(msg)
        _verify_compat(payload, compat, secret)
    try:
        body = json.loads(payload)
    except ValueError as exc:
        msg = "Webhook payload is not valid JSON."
        raise WebhookVerificationError(msg) from exc
    if not isinstance(body, dict):
        msg = "Webhook payload is not a JSON object."
        raise WebhookVerificationError(msg)
    return body


def _model_for(body: Mapping[str, Any]) -> type[WebhookEvent]:
    if {"id", "type", "data"} <= body.keys():
        return EnvelopeEventWebhook
    if {"batch_id", "phase"} <= body.keys():
        return BatchStatusWebhook
    if {"category", "seq"} <= body.keys():
        return LiveEventWebhook
    return CallObject


def construct_event(
    payload: bytes,
    headers: Mapping[str, str],
    secret: str,
    tolerance_s: int = DEFAULT_TOLERANCE_S,
    *,
    now: Callable[[], float] = time.time,
) -> WebhookEvent:
    """Verify, then validate the body as the webhook model its keys identify.

    Envelope events (``id``, ``type``, ``data``), batch phases (``batch_id``, ``phase``), compat live events
    (``category``, ``seq``), and otherwise the Call Object (format ``compat``). Fields this SDK version does
    not know are ignored.
    """
    body = verify(payload, headers, secret, tolerance_s, now=now)
    return validate_known_fields(_model_for(body), body)
