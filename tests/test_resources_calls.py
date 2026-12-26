"""``client.calls`` behaviour (specs/26 §2.2): bodies, headers, the legacy list, transcripts, export, SSE."""

from __future__ import annotations

import json
import uuid
from typing import Any

import httpx
import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, CallLiveEvent, CallModal, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
CALL_ID = "0193c5d2-7b1e-7a10-9a52-1f3b0d4e6a77"


def _call_id(page: int, n: int) -> str:
    return str(uuid.UUID(int=page * 10 + n))


def _call_page(cursor: str | None, calls: int, next_cursor: str | None) -> dict[str, Any]:
    item = example("calls_list")["calls"][0]
    number = int(cursor.removeprefix("c")) if cursor else 1
    page: dict[str, Any] = {"calls": [{**item, "call_id": _call_id(number, n)} for n in range(calls)]}
    page.update(count=calls, next_cursor=next_cursor, status="success")
    if cursor is None:
        page["total_count"] = 5
    return page


@FLAVOURS
async def test_send_posts_the_body_with_the_byo_key_header_and_an_explicit_idempotency_key(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/calls").respond(200, json=example("calls_send"))

    sent = await materialize(
        root(flavour, client, aclient).calls.send(
            phone_number="+14155550123",
            task="Confirm the booking.",
            from_="+14155550999",
            request_data={"name": "Ana"},
            encrypted_key="ek_live_1",
            idempotency_key="idem-1",
        )
    )

    assert isinstance(sent, models.SendCallResponse)
    request = route.calls.last.request
    assert json.loads(request.content) == {
        "phone_number": "+14155550123",
        "task": "Confirm the booking.",
        "from": "+14155550999",
        "request_data": {"name": "Ana"},
    }
    assert request.headers["encrypted_key"] == "ek_live_1"
    assert request.headers["Idempotency-Key"] == "idem-1"


@FLAVOURS
async def test_send_without_a_byo_key_sends_no_encrypted_key_header(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/calls").respond(200, json=example("calls_send"))

    await materialize(root(flavour, client, aclient).calls.send(phone_number="+14155550123", task="Hi"))

    assert "encrypted_key" not in route.calls.last.request.headers


@FLAVOURS
async def test_list_walks_every_page_resending_the_filters_with_the_cursor(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    pages = {
        None: _call_page(None, 2, "c2"),
        "c2": _call_page("c2", 2, "c3"),
        "c3": _call_page("c3", 1, None),
    }
    route = api.get("/v1/calls").mock(
        side_effect=lambda request: httpx.Response(200, json=pages[request.url.params.get("cursor")])
    )

    listing = root(flavour, client, aclient).calls.list(limit=2, status="completed", from_="+14155550999")
    assert route.call_count == 0  # lazy until iterated
    calls = await materialize(listing)

    ids = [str(call.call_id) for call in calls]
    assert ids == [_call_id(1, 0), _call_id(1, 1), _call_id(2, 0), _call_id(2, 1), _call_id(3, 0)]
    assert all(isinstance(call, models.CallListItem) for call in calls)
    sent = [dict(call.request.url.params) for call in route.calls]
    base = {"limit": "2", "status": "completed", "from": "+14155550999"}
    assert sent == [base, {**base, "cursor": "c2"}, {**base, "cursor": "c3"}]


@FLAVOURS
async def test_list_first_page_carries_the_total_count(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/calls").respond(200, json=_call_page(None, 2, "c2"))

    first = await materialize(root(flavour, client, aclient).calls.list(limit=2).first_page())

    assert isinstance(first, models.CallListResponse)
    assert first.total_count == 5
    assert route.call_count == 1


@FLAVOURS
async def test_list_stops_on_an_empty_page_even_with_a_cursor(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/calls").respond(200, json=_call_page(None, 0, "c2"))

    assert await materialize(root(flavour, client, aclient).calls.list()) == []


@FLAVOURS
async def test_transcript_is_a_model_for_json_and_text_for_subtitles(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    vtt = "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nHello\n"

    def answer(request: httpx.Request) -> httpx.Response:
        if request.url.params["format"] == "json":
            return httpx.Response(200, json=example("calls_transcript"))
        return httpx.Response(200, text=vtt, headers={"content-type": "text/vtt"})

    api.get(f"/v1/calls/{CALL_ID}/transcript").mock(side_effect=answer)
    calls = root(flavour, client, aclient).calls

    assert isinstance(await materialize(calls.transcript(CALL_ID)), models.TranscriptResponse)
    assert await materialize(calls.transcript(CALL_ID, format="vtt")) == vtt


@FLAVOURS
async def test_export_returns_the_csv_text_and_sends_the_filters(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    csv = "call_id,status\nc1,completed\n"
    route = api.get("/v1/calls/export").respond(200, text=csv, headers={"content-type": "text/csv"})

    exported = await materialize(
        root(flavour, client, aclient).calls.export(from_="+14155550999", inbound=False)
    )

    assert exported == csv
    assert dict(route.calls.last.request.url.params) == {"from": "+14155550999", "inbound": "false"}


@FLAVOURS
async def test_events_yield_typed_live_events_and_resume_from_the_last_event_id(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    frames = example("calls_events_stream", "text/event-stream")
    route = api.get(f"/v1/calls/{CALL_ID}/events/stream").respond(
        200, text=frames, headers={"content-type": "text/event-stream"}
    )

    stream = root(flavour, client, aclient).calls.events(CALL_ID, last_event_id="56")
    events = await materialize(stream)

    assert len(events) == 1
    event = events[0]
    assert isinstance(event, CallLiveEvent)
    assert (event.type, event.seq, event.message) == ("call.latency", 57, "LLM: 266ms")
    assert route.calls.last.request.headers["Last-Event-ID"] == "56"
    assert stream.last_event_id == "57"


@FLAVOURS
async def test_control_posts_the_typed_command(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post(f"/v1/calls/{CALL_ID}/control").respond(200, json=example("calls_control"))

    result = await materialize(
        root(flavour, client, aclient).calls.control(CALL_ID, type="say", text="One moment please.")
    )

    assert isinstance(result, models.CallControlResponse)
    assert json.loads(route.calls.last.request.content) == {"type": "say", "text": "One moment please."}


@FLAVOURS
async def test_path_values_are_url_quoted(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get(url__regex=r"/v1/calls/.*").respond(200, json=example("calls_get"))

    await materialize(root(flavour, client, aclient).calls.get("a/b c"))

    assert route.calls.last.request.url.raw_path == b"/v1/calls/a%2Fb%20c"


@FLAVOURS
async def test_stop_active_without_filters_sends_no_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/calls/active/stop").respond(200, json=example("calls_stop_active"))
    calls = root(flavour, client, aclient).calls

    await materialize(calls.stop_active())
    await materialize(calls.stop_active(pathway_id="pw-1"))

    assert route.calls[0].request.content == b""
    assert json.loads(route.calls[1].request.content) == {"pathway_id": "pw-1"}


def test_resources_are_cached_per_client(client: CallModal, aclient: AsyncCallModal) -> None:
    assert client.calls is client.calls
    assert repr(client.calls) == "Calls()"
    assert repr(aclient.calls) == "AsyncCalls()"
    assert repr(client.calls.list(limit=1)) == "SyncCallList(params={'limit': 1})"
    assert repr(aclient.calls.list(limit=1)) == "AsyncCallList(params={'limit': 1})"
