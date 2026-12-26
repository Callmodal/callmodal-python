"""Webhook verification against the shared vectors (specs/26 §2.2, §8; specs/19 §8)."""

from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
from typing import Any

import pytest

from callmodal import WebhookVerificationError, webhooks
from callmodal.models import BatchStatusWebhook, CallObject, EnvelopeEventWebhook, LiveEventWebhook

OPENAPI = Path(__file__).resolve().parents[1] / "openapi"
VECTORS: list[dict[str, Any]] = json.loads(
    (OPENAPI / "fixtures" / "webhook_signature_vectors.json").read_text()
)["vectors"]
IDS = [vector["name"] for vector in VECTORS]


def _at(timestamp: float) -> Any:
    return lambda: timestamp


def _sign(secret: str, timestamp: int, body: bytes) -> dict[str, str]:
    v1 = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    compat = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return {"X-CM-Signature": f"t={timestamp},v1={v1}", "X-Webhook-Signature": compat}


@pytest.mark.parametrize("vector", VECTORS, ids=IDS)
def test_vectors_verify_with_every_active_secret(vector: dict[str, Any]) -> None:
    body = vector["body"].encode()
    headers = {"x-cm-signature": vector["x_cm_signature"]}
    for secret in vector["secrets"]:
        assert webhooks.verify(body, headers, secret, now=_at(vector["timestamp"] + 299)) == json.loads(body)


@pytest.mark.parametrize("vector", VECTORS, ids=IDS)
def test_vectors_verify_with_the_compat_header(vector: dict[str, Any]) -> None:
    body = vector["body"].encode()
    headers = {"X-Webhook-Signature": vector["x_webhook_signature"]}

    assert webhooks.verify(body, headers, vector["secrets"][0], now=_at(0)) == json.loads(body)
    if len(vector["secrets"]) > 1:
        with pytest.raises(WebhookVerificationError):
            webhooks.verify(body, headers, vector["secrets"][1], now=_at(0))


def test_rotation_accepts_the_second_v1() -> None:
    rotation = next(v for v in VECTORS if v["name"] == "rotation")
    old_secret = rotation["secrets"][1]
    body = rotation["body"].encode()

    result = webhooks.verify(
        body, {"X-CM-Signature": rotation["x_cm_signature"]}, old_secret, now=_at(1_700_000_000)
    )

    assert result == {"a": 1}


def test_signed_header_wins_over_compat() -> None:
    body = b'{"a":1}'
    headers = _sign("whsec_test", 1_700_000_000, body)
    headers["X-Webhook-Signature"] = "0" * 64

    assert webhooks.verify(body, headers, "whsec_test", now=_at(1_700_000_000)) == {"a": 1}


@pytest.mark.parametrize(
    ("payload", "headers", "secret", "now"),
    [
        pytest.param(
            b'{"a":2}',
            _sign("whsec_test", 1_700_000_000, b'{"a":1}'),
            "whsec_test",
            1_700_000_000,
            id="tampered",
        ),
        pytest.param(
            b'{"a":1}',
            _sign("whsec_test", 1_700_000_000, b'{"a":1}'),
            "whsec_other",
            1_700_000_000,
            id="wrong-secret",
        ),
        pytest.param(
            b'{"a":1}',
            _sign("whsec_test", 1_700_000_000, b'{"a":1}'),
            "whsec_test",
            1_700_000_301,
            id="expired",
        ),
        pytest.param(
            b'{"a":1}',
            _sign("whsec_test", 1_700_000_000, b'{"a":1}'),
            "whsec_test",
            1_699_999_699,
            id="future",
        ),
        pytest.param(b'{"a":1}', {"X-CM-Signature": "garbage"}, "whsec_test", 0, id="malformed"),
        pytest.param(b'{"a":1}', {"X-CM-Signature": "t=abc,v1=00"}, "whsec_test", 0, id="bad-timestamp"),
        pytest.param(b'{"a":1}', {"X-CM-Signature": "t=1700000000"}, "whsec_test", 1_700_000_000, id="no-v1"),
        pytest.param(b'{"a":1}', {"X-Webhook-Signature": "deadbeef"}, "whsec_test", 0, id="compat-mismatch"),
        pytest.param(b'{"a":1}', {}, "whsec_test", 0, id="no-header"),
    ],
)
def test_verification_failures(payload: bytes, headers: dict[str, str], secret: str, now: float) -> None:
    with pytest.raises(WebhookVerificationError):
        webhooks.verify(payload, headers, secret, now=_at(now))


def test_custom_tolerance() -> None:
    body = b'{"a":1}'
    headers = _sign("whsec_test", 1_700_000_000, body)

    assert webhooks.verify(body, headers, "whsec_test", tolerance_s=600, now=_at(1_700_000_500)) == {"a": 1}
    with pytest.raises(WebhookVerificationError, match="tolerance"):
        webhooks.verify(body, headers, "whsec_test", tolerance_s=10, now=_at(1_700_000_011))


@pytest.mark.parametrize("body", [b"not json", b"[1, 2]"])
def test_signed_non_object_bodies_are_rejected(body: bytes) -> None:
    with pytest.raises(WebhookVerificationError):
        webhooks.verify(body, _sign("whsec_test", 5, body), "whsec_test", now=_at(5))


def _example(name: str) -> dict[str, Any]:
    """The schema's OpenAPI example with the nullable required fields the document omits set to null.

    The server always sends those keys (``null`` when unset); the published examples leave the nulls out.
    """
    schema = json.loads((OPENAPI / "openapi.json").read_text())["components"]["schemas"][name]
    example: dict[str, Any] = dict(schema["examples"][0])
    for field in schema.get("required", []):
        example.setdefault(field, None)
    return example


@pytest.mark.parametrize(
    ("schema", "model"),
    [
        ("EnvelopeEventWebhook", EnvelopeEventWebhook),
        ("BatchStatusWebhook", BatchStatusWebhook),
        ("LiveEventWebhook", LiveEventWebhook),
        ("CallObject", CallObject),
    ],
)
def test_construct_event_returns_the_typed_model(schema: str, model: type[Any]) -> None:
    body = json.dumps(_example(schema)).encode()

    event = webhooks.construct_event(body, _sign("whsec_test", 100, body), "whsec_test", now=_at(100))

    assert type(event) is model


def test_construct_event_verifies_first() -> None:
    body = json.dumps(_example("CallObject")).encode()
    with pytest.raises(WebhookVerificationError):
        webhooks.construct_event(body, _sign("whsec_test", 100, b"{}"), "whsec_test", now=_at(100))


@pytest.mark.parametrize("vector", [v for v in VECTORS if len(v["secrets"]) == 1], ids=lambda v: v["name"])
def test_sign_reproduces_the_single_secret_vectors(vector: dict[str, Any]) -> None:
    body = vector["body"].encode()
    headers = webhooks.sign(body, vector["secrets"][0], timestamp=vector["timestamp"])
    assert headers == {
        "X-CM-Timestamp": str(vector["timestamp"]),
        "X-CM-Signature": vector["x_cm_signature"],
        "X-Webhook-Signature": vector["x_webhook_signature"],
    }


def test_signed_headers_verify_and_default_to_now() -> None:
    body = b'{"id":"evt_1","type":"call.completed","data":{}}'
    headers = webhooks.sign(body, "whsec_cli_abc", now=_at(1700000000.9))
    assert headers["X-CM-Timestamp"] == "1700000000"
    assert webhooks.verify(body, headers, "whsec_cli_abc", now=_at(1700000001)) == json.loads(body)
    with pytest.raises(WebhookVerificationError):
        webhooks.verify(body, headers, "whsec_other", now=_at(1700000001))


@pytest.mark.parametrize(
    ("body", "model"),
    [
        pytest.param(
            {
                "id": "evt_0193c5d27a417c3e9b1f2d8e4a6c0f13",
                "type": "number.released",
                "created_at": "2026-12-09T10:00:00.000Z",
                "org_id": "0193c5d2-7a41-7c3e-9b1f-2d8e4a6c0f13",
                "call_id": None,
                "batch_id": None,
                "conversation_id": None,
                "data": {},
            },
            EnvelopeEventWebhook,
            id="envelope",
        ),
        pytest.param(
            {
                "category": "latency",
                "seq": 57,
                "level": "info",
                "message": "LLM: 266ms",
                "call_id": None,
                "created_at": "2026-12-09T10:00:00.000Z",
                "data": {},
                "metadata": {},
            },
            LiveEventWebhook,
            id="live",
        ),
    ],
)
def test_construct_event_ignores_fields_added_after_this_sdk_version(
    body: dict[str, Any], model: type[Any]
) -> None:
    payload = json.dumps({**body, "added_later": {"a": 1}}).encode()
    headers = _sign("whsec_test", 1_700_000_000, payload)

    event = webhooks.construct_event(payload, headers, "whsec_test", now=_at(1_700_000_000))

    assert isinstance(event, model)
    assert "added_later" not in event.model_dump()
