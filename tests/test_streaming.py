"""SSE decoding and Last-Event-ID resume (specs/26 §2.2, §9; specs/19 §9)."""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from typing import Any

import httpx
import pytest
import respx

from callmodal import APIConnectionError, AsyncCallModal, CallModal, NotFoundError, ServerSentEvent
from callmodal._streaming import SSEDecoder


def _decode(*chunks: str) -> list[ServerSentEvent]:
    decoder = SSEDecoder()
    events: list[ServerSentEvent] = []
    for chunk in chunks:
        events.extend(decoder.feed(chunk))
    return events


def test_decoder_joins_multi_line_data_and_reads_fields() -> None:
    events = _decode('id: 7\nevent: call.latency\ndata: {"a":\ndata: 1}\nretry: 2500\n\n')

    assert events == [ServerSentEvent(data='{"a":\n1}', event="call.latency", id="7", retry=2500)]
    assert events[0].json() == {"a": 1}


def test_decoder_skips_comments_and_empty_events() -> None:
    events = _decode(": heartbeat\n\n", "event: ping\n\n", "data: x\n\n")

    assert events == [ServerSentEvent(data="x")]


def test_decoder_handles_crlf_cr_and_split_chunks() -> None:
    events = _decode("data: one\r", "\n\r\ndata: two\r\rdata:three\n", "\n")

    assert [event.data for event in events] == ["one", "two", "three"]


def test_decoder_keeps_the_last_event_id_and_ignores_bad_fields() -> None:
    events = _decode("id: 1\ndata: a\n\ndata: b\n\nid: bad\0id\nretry: soon\nfield-only\ndata\n\n")

    assert [(event.id, event.data, event.retry) for event in events] == [
        ("1", "a", None),
        ("1", "b", None),
        ("1", "", None),
    ]


def test_decoder_discards_an_unterminated_event() -> None:
    decoder = SSEDecoder(last_event_id="3")

    assert decoder.feed("id: 4\ndata: partial\n") == []
    assert decoder.last_event_id == "4"


def test_decoder_data_without_space_and_with_colons() -> None:
    events = _decode("data:a: b\n\n")
    assert events[0].data == "a: b"


class _DroppingStream(httpx.SyncByteStream):
    def __init__(self, chunks: list[bytes], *, drop: bool) -> None:
        self._chunks = chunks
        self._drop = drop

    def __iter__(self) -> Iterator[bytes]:
        yield from self._chunks
        if self._drop:
            raise httpx.RemoteProtocolError("peer closed connection")


class _AsyncDroppingStream(httpx.AsyncByteStream):
    def __init__(self, chunks: list[bytes], *, drop: bool) -> None:
        self._chunks = chunks
        self._drop = drop

    async def __aiter__(self) -> AsyncIterator[bytes]:
        for chunk in self._chunks:
            yield chunk
        if self._drop:
            raise httpx.ReadError("connection reset")


def _sse(*chunks: bytes, drop: bool, is_async: bool = False) -> httpx.Response:
    stream: Any = (
        _AsyncDroppingStream(list(chunks), drop=drop)
        if is_async
        else _DroppingStream(list(chunks), drop=drop)
    )
    return httpx.Response(200, headers={"Content-Type": "text/event-stream"}, stream=stream)


def test_stream_resumes_with_last_event_id(client: CallModal, api: respx.MockRouter, sleeps: Any) -> None:
    route = api.get("/v1/calls/c1/events").mock(
        side_effect=[
            _sse(b'id: 4\ndata: {"seq":4}\n\n', b'id: 5\ndata: {"seq":5}\n\n', drop=True),
            _sse(b'id: 6\ndata: {"seq":6}\n\n', drop=False),
        ]
    )
    stream = client.stream_events("/v1/calls/c1/events", params={"replay": "true"})

    seqs = [event.json()["seq"] for event in stream]

    assert seqs == [4, 5, 6]
    assert stream.last_event_id == "6"
    first, second = (call.request.headers for call in route.calls)
    assert "Last-Event-ID" not in first
    assert first["Accept"] == "text/event-stream"
    assert second["Last-Event-ID"] == "5"
    assert route.calls.last.request.url.params["replay"] == "true"
    assert len(sleeps.delays) == 1


def test_stream_starts_from_a_given_event_id(client: CallModal, api: respx.MockRouter) -> None:
    route = api.get("/v1/events/stream").mock(return_value=_sse(b"id: 10\ndata: x\n\n", drop=False))

    events = list(client.stream_events("/v1/events/stream", last_event_id="9"))

    assert [event.id for event in events] == ["10"]
    assert route.calls.last.request.headers["Last-Event-ID"] == "9"


def test_server_retry_field_sets_the_reconnect_delay(
    client: CallModal, api: respx.MockRouter, sleeps: Any
) -> None:
    api.get("/v1/events/stream").mock(
        side_effect=[_sse(b"retry: 1500\nid: 1\ndata: a\n\n", drop=True), _sse(b"", drop=False)]
    )

    assert [event.data for event in client.stream_events("/v1/events/stream")] == ["a"]
    assert sleeps.delays == [1.5]


def test_consecutive_failures_are_capped(client: CallModal, api: respx.MockRouter, sleeps: Any) -> None:
    route = api.get("/v1/events/stream").mock(side_effect=lambda request: _sse(drop=True))

    with pytest.raises(APIConnectionError, match="3 times"):
        list(client.stream_events("/v1/events/stream"))

    assert route.call_count == 3  # first connection + max_retries=2 reconnects
    assert len(sleeps.delays) == 2


def test_an_event_resets_the_failure_count(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/events/stream").mock(
        side_effect=[
            _sse(b"id: 1\ndata: a\n\n", drop=True),
            _sse(b"id: 2\ndata: b\n\n", drop=True),
            _sse(b"id: 3\ndata: c\n\n", drop=True),
            _sse(b"id: 4\ndata: d\n\n", drop=False),
        ]
    )

    assert [event.id for event in client.stream_events("/v1/events/stream")] == ["1", "2", "3", "4"]


def test_status_errors_are_not_retried_by_the_stream(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/calls/missing/events").mock(
        return_value=httpx.Response(
            404, json={"status": "error", "message": "no", "errors": [{"error": "NOT_FOUND"}]}
        )
    )

    with pytest.raises(NotFoundError):
        list(client.stream_events("/v1/calls/missing/events"))


async def test_async_stream_resumes(aclient: AsyncCallModal, api: respx.MockRouter, sleeps: Any) -> None:
    route = api.get("/v1/calls/c1/events").mock(
        side_effect=[
            _sse(b"id: 5\ndata: five\n\n", drop=True, is_async=True),
            _sse(b"id: 6\ndata: six\n\n", drop=False, is_async=True),
        ]
    )
    stream = aclient.stream_events("/v1/calls/c1/events")

    data = [event.data async for event in stream]

    assert data == ["five", "six"]
    assert stream.last_event_id == "6"
    assert route.calls.last.request.headers["Last-Event-ID"] == "5"
    assert len(sleeps.delays) == 1


async def test_async_stream_failure_cap(aclient: AsyncCallModal, api: respx.MockRouter) -> None:
    api.get("/v1/events/stream").mock(side_effect=lambda request: _sse(drop=True, is_async=True))

    with pytest.raises(APIConnectionError):
        [event async for event in aclient.stream_events("/v1/events/stream")]
