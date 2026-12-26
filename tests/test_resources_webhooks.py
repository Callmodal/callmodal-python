"""``client.webhooks`` (specs/26 §2.2; specs/19): the org event stream, endpoints and deliveries."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterator
from typing import Any

import httpx
import pytest
import respx
from sdk_ops import example, materialize, root

import callmodal
from callmodal import AsyncCallModal, CallModal, models
from callmodal._streaming import AsyncOrgEventStream, OrgEventStream
from callmodal.webhooks import construct_event, verify

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
EVT_0, EVT_1, EVT_2 = (f"evt_{n:032x}" for n in range(3))


def _frame(event_id: str, event_type: str) -> bytes:
    body = {
        "id": event_id,
        "type": event_type,
        "created_at": "2026-12-09T10:00:00Z",
        "org_id": "0193c5d0-1b2c-7d3e-8f40-5a6b7c8d9e0f",
        "call_id": None,
        "batch_id": None,
        "conversation_id": None,
        "data": {"n": event_id},
    }
    return f"id: {event_id}\nevent: {event_type}\ndata: {json.dumps(body)}\n\n".encode()


class _Dropping(httpx.SyncByteStream, httpx.AsyncByteStream):
    """Yields its chunks, then drops the connection when ``drop``."""

    def __init__(self, chunks: list[bytes], *, drop: bool) -> None:
        self._chunks = chunks
        self._drop = drop

    def __iter__(self) -> Iterator[bytes]:
        yield from self._chunks
        if self._drop:
            raise httpx.RemoteProtocolError("peer closed connection")

    async def __aiter__(self) -> AsyncIterator[bytes]:
        for chunk in self._chunks:
            yield chunk
        if self._drop:
            raise httpx.ReadError("connection reset")


def _sse(*chunks: bytes, drop: bool) -> httpx.Response:
    stream: Any = _Dropping(list(chunks), drop=drop)
    return httpx.Response(200, headers={"Content-Type": "text/event-stream"}, stream=stream)


@FLAVOURS
async def test_events_yield_envelope_events_filtered_by_comma_joined_types(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    frames = example("events_stream", "text/event-stream")
    route = api.get("/v1/events/stream").respond(
        200, text=frames, headers={"content-type": "text/event-stream"}
    )

    stream = root(flavour, client, aclient).webhooks.events(types=["call.*", "sms.received"])
    events = await materialize(stream)

    assert isinstance(stream, OrgEventStream | AsyncOrgEventStream)
    [event] = events
    assert isinstance(event, models.EnvelopeEventWebhook)
    assert event.type.value == "call.latency"
    assert route.calls.last.request.url.params["types"] == "call.*,sms.received"
    assert stream.last_event_id == "evt_0193c5d27a417c3e9b1f2d8e4a6c0f13"


@FLAVOURS
async def test_events_without_types_send_no_filter_and_a_string_passes_as_is(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/events/stream").mock(side_effect=lambda _request: _sse(drop=False))
    webhooks = root(flavour, client, aclient).webhooks

    await materialize(webhooks.events())
    await materialize(webhooks.events(types="batch.*"))

    assert "types" not in route.calls[0].request.url.params
    assert route.calls[1].request.url.params["types"] == "batch.*"


@FLAVOURS
async def test_events_resume_with_last_event_id_after_a_drop(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/events/stream").mock(
        side_effect=[
            _sse(_frame(EVT_1, "call.started"), drop=True),
            _sse(_frame(EVT_2, "call.answered"), drop=False),
        ]
    )

    stream = root(flavour, client, aclient).webhooks.events(types="call.*", last_event_id=EVT_0)
    events = await materialize(stream)

    assert [event.id for event in events] == [EVT_1, EVT_2]
    first, second = (call.request.headers for call in route.calls)
    assert first["Last-Event-ID"] == EVT_0
    assert second["Last-Event-ID"] == EVT_1
    assert stream.last_event_id == EVT_2


@FLAVOURS
async def test_raw_frames_keep_the_exact_data_text(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    text = '{"id":"evt_1","type":"call.started","created_at":"2026-12-09T10:00:00.000000Z","data":{}}'
    api.get("/v1/events/stream").respond(
        200,
        text=f"id: evt_1\nevent: call.started\ndata: {text}\n\n",
        headers={"content-type": "text/event-stream"},
    )

    stream = root(flavour, client, aclient).webhooks.events(types="call.*")
    frames = await materialize(stream.raw())

    assert [(frame.id, frame.event, frame.data) for frame in frames] == [("evt_1", "call.started", text)]
    assert stream.last_event_id == "evt_1"


@FLAVOURS
async def test_endpoint_test_body_is_optional_and_replay_posts(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    tested = api.post("/v1/webhooks/endpoints/ep-1/test").respond(
        200, json=example("webhooks_endpoints_test")
    )
    replay = api.post("/v1/webhooks/deliveries/dl-1/replay").respond(
        200, json=example("webhooks_deliveries_replay")
    )
    webhooks = root(flavour, client, aclient).webhooks

    await materialize(webhooks.endpoints.test("ep-1"))
    result = await materialize(webhooks.endpoints.test("ep-1", event_type="call.completed"))
    delivery = await materialize(webhooks.deliveries.replay("dl-1"))

    assert isinstance(result, models.WebhookTestResult)
    assert tested.calls[0].request.content == b""
    assert json.loads(tested.calls[1].request.content) == {"event_type": "call.completed"}
    assert isinstance(delivery, models.WebhookDeliveryView)
    assert replay.calls.last.request.headers["Idempotency-Key"]


def test_the_signature_helper_module_is_still_callmodal_webhooks() -> None:
    assert callmodal.webhooks.verify is verify
    assert callable(construct_event)
    assert callmodal.webhooks.__name__ == "callmodal.webhooks"
