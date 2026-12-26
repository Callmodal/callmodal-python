"""Server-sent events (specs/19 §9) with ``Last-Event-ID`` resume (specs/26 §2.2).

:class:`SSEDecoder` follows the WHATWG event-stream parsing rules: lines end in CRLF, LF or CR; ``:``
lines are comments; ``data`` lines join with ``\\n``; a blank line dispatches; an event left unterminated
when the stream ends is discarded. The event streams reconnect after a dropped connection, sending the last
seen event id, and give up after ``max_retries`` consecutive failures (a received event resets the count).
A clean server close ends iteration.

:class:`CallEventStream` / :class:`AsyncCallEventStream` type the per-call stream of ``client.calls.events``:
each frame's data is the specs/19 §5 ``compat-live`` body and its event name the event type.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Mapping
from dataclasses import dataclass
from typing import Any

import httpx

from ._errors import APIConnectionError
from ._validation import validate_known_fields
from .models import EnvelopeEventWebhook, LiveEventWebhook

__all__ = [
    "AsyncCallEventStream",
    "AsyncEventStream",
    "AsyncOrgEventStream",
    "CallEventStream",
    "CallLiveEvent",
    "OrgEventStream",
    "SSEDecoder",
    "ServerSentEvent",
    "SyncEventStream",
]

_STREAM_ERRORS = (httpx.TransportError, APIConnectionError)
_MS_PER_SECOND = 1000.0


@dataclass(frozen=True)
class ServerSentEvent:
    """One dispatched event; ``id`` is the stream's last event id when it was dispatched."""

    data: str
    event: str = "message"
    id: str | None = None
    retry: int | None = None

    def json(self) -> Any:
        """``data`` decoded as JSON."""
        return json.loads(self.data)


class SSEDecoder:
    """Incremental decoder: :meth:`feed` text chunks, collect the events they complete."""

    def __init__(self, last_event_id: str | None = None) -> None:
        self.last_event_id = last_event_id
        self.retry: int | None = None
        self._buffer = ""
        self._data: list[str] = []
        self._event = ""

    def feed(self, chunk: str) -> list[ServerSentEvent]:
        """Events completed by ``chunk``."""
        self._buffer += chunk
        events: list[ServerSentEvent] = []
        for line in self._take_lines():
            event = self._process(line)
            if event is not None:
                events.append(event)
        return events

    def _take_lines(self) -> Iterator[str]:
        while True:
            cut = _line_end(self._buffer)
            if cut is None:
                return
            end, width = cut
            line, self._buffer = self._buffer[:end], self._buffer[end + width :]
            yield line

    def _process(self, line: str) -> ServerSentEvent | None:
        if not line:
            return self._dispatch()
        if line.startswith(":"):
            return None
        name, _, value = line.partition(":")
        self._apply(name, value.removeprefix(" "))
        return None

    def _apply(self, name: str, value: str) -> None:
        if name == "data":
            self._data.append(value)
        elif name == "event":
            self._event = value
        elif name == "id" and "\0" not in value:
            self.last_event_id = value
        elif name == "retry" and value.isascii() and value.isdigit():
            self.retry = int(value)

    def _dispatch(self) -> ServerSentEvent | None:
        data, event = self._data, self._event
        self._data, self._event = [], ""
        if not data:
            return None
        return ServerSentEvent(
            data="\n".join(data), event=event or "message", id=self.last_event_id, retry=self.retry
        )


def _line_end(buffer: str) -> tuple[int, int] | None:
    """``(index, width)`` of the first line terminator; a CR at the very end waits for a possible LF."""
    for index, char in enumerate(buffer):
        if char == "\n":
            return index, 1
        if char == "\r":
            if index + 1 == len(buffer):
                return None
            return index, 2 if buffer[index + 1] == "\n" else 1
    return None


def _resume_headers(last_event_id: str | None) -> dict[str, str]:
    headers = {"Accept": "text/event-stream", "Cache-Control": "no-cache"}
    if last_event_id is not None:
        headers["Last-Event-ID"] = last_event_id
    return headers


class _StreamState:
    def __init__(self, *, max_retries: int, delay: Callable[[int], float], last_event_id: str | None) -> None:
        self.max_retries = max_retries
        self.last_event_id = last_event_id
        self.retry_ms: int | None = None
        self._delay = delay
        self._failures = 0

    def received(self, event: ServerSentEvent) -> None:
        self._failures = 0
        if event.id is not None:
            self.last_event_id = event.id
        if event.retry is not None:
            self.retry_ms = event.retry

    def failed(self, exc: Exception) -> float:
        """The delay before reconnecting; raises :class:`APIConnectionError` past ``max_retries``."""
        self._failures += 1
        if self._failures > self.max_retries:
            msg = f"Event stream dropped {self._failures} times in a row."
            raise APIConnectionError(msg) from exc
        if self.retry_ms is not None:
            return self.retry_ms / _MS_PER_SECOND
        return self._delay(self._failures - 1)


class SyncEventStream:
    """Iterate :class:`ServerSentEvent` objects; reconnects transparently."""

    def __init__(
        self,
        open_stream: Callable[[Mapping[str, str]], httpx.Response],
        *,
        max_retries: int,
        delay: Callable[[int], float],
        sleep: Callable[[float], None],
        last_event_id: str | None = None,
    ) -> None:
        self._open = open_stream
        self._sleep = sleep
        self._state = _StreamState(max_retries=max_retries, delay=delay, last_event_id=last_event_id)

    @property
    def last_event_id(self) -> str | None:
        """The id of the last event received (sent as ``Last-Event-ID`` on reconnect)."""
        return self._state.last_event_id

    def __iter__(self) -> Iterator[ServerSentEvent]:
        while True:
            try:
                yield from self._read_once()
            except _STREAM_ERRORS as exc:
                self._sleep(self._state.failed(exc))
            else:
                return

    def _read_once(self) -> Iterator[ServerSentEvent]:
        response = self._open(_resume_headers(self._state.last_event_id))
        try:
            decoder = SSEDecoder(self._state.last_event_id)
            for chunk in response.iter_text():
                for event in decoder.feed(chunk):
                    self._state.received(event)
                    yield event
        finally:
            response.close()


class AsyncEventStream:
    """``async for`` over :class:`ServerSentEvent` objects; reconnects transparently."""

    def __init__(
        self,
        open_stream: Callable[[Mapping[str, str]], Awaitable[httpx.Response]],
        *,
        max_retries: int,
        delay: Callable[[int], float],
        sleep: Callable[[float], Awaitable[None]],
        last_event_id: str | None = None,
    ) -> None:
        self._open = open_stream
        self._sleep = sleep
        self._state = _StreamState(max_retries=max_retries, delay=delay, last_event_id=last_event_id)

    @property
    def last_event_id(self) -> str | None:
        """The id of the last event received (sent as ``Last-Event-ID`` on reconnect)."""
        return self._state.last_event_id

    async def __aiter__(self) -> AsyncIterator[ServerSentEvent]:
        while True:
            try:
                async for event in self._read_once():
                    yield event
            except _STREAM_ERRORS as exc:
                await self._sleep(self._state.failed(exc))
            else:
                return

    async def _read_once(self) -> AsyncIterator[ServerSentEvent]:
        response = await self._open(_resume_headers(self._state.last_event_id))
        try:
            decoder = SSEDecoder(self._state.last_event_id)
            async for chunk in response.aiter_text():
                for event in decoder.feed(chunk):
                    self._state.received(event)
                    yield event
        finally:
            await response.aclose()


class CallLiveEvent(LiveEventWebhook):
    """One live call event: the ``compat-live`` body (specs/19 §5) plus ``type``, the SSE event name."""

    type: str


def _live_event(event: ServerSentEvent) -> CallLiveEvent:
    body = event.json()
    payload = body if isinstance(body, dict) else {}
    return validate_known_fields(CallLiveEvent, {**payload, "type": event.event})


class CallEventStream:
    """Iterate a call's :class:`CallLiveEvent` objects; resumes with ``Last-Event-ID`` after a drop."""

    def __init__(self, events: SyncEventStream) -> None:
        self._events = events

    @property
    def last_event_id(self) -> str | None:
        """The ``seq`` of the last event received, as sent in ``Last-Event-ID``."""
        return self._events.last_event_id

    def __iter__(self) -> Iterator[CallLiveEvent]:
        for event in self._events:
            yield _live_event(event)


class AsyncCallEventStream:
    """``async for`` over a call's :class:`CallLiveEvent` objects; resumes with ``Last-Event-ID``."""

    def __init__(self, events: AsyncEventStream) -> None:
        self._events = events

    @property
    def last_event_id(self) -> str | None:
        """The ``seq`` of the last event received, as sent in ``Last-Event-ID``."""
        return self._events.last_event_id

    async def __aiter__(self) -> AsyncIterator[CallLiveEvent]:
        async for event in self._events:
            yield _live_event(event)


def _org_event(event: ServerSentEvent) -> EnvelopeEventWebhook:
    return validate_known_fields(EnvelopeEventWebhook, event.json())


class OrgEventStream:
    """Iterate the org's new events (:class:`EnvelopeEventWebhook`, specs/19 §7) from
    ``GET /v1/events/stream``; resumes with ``Last-Event-ID`` after a drop.
    """

    def __init__(self, events: SyncEventStream) -> None:
        self._events = events

    @property
    def last_event_id(self) -> str | None:
        """The id of the last event received, as sent in ``Last-Event-ID``."""
        return self._events.last_event_id

    def __iter__(self) -> Iterator[EnvelopeEventWebhook]:
        for event in self._events:
            yield _org_event(event)

    def raw(self) -> Iterator[ServerSentEvent]:
        """The frames unvalidated: ``data`` is the exact JSON text the server sent (for byte-exact
        forwarding); consume either this or the stream itself, not both.
        """
        yield from self._events


class AsyncOrgEventStream:
    """``async for`` over the org's new events (:class:`EnvelopeEventWebhook`); resumes with
    ``Last-Event-ID``.
    """

    def __init__(self, events: AsyncEventStream) -> None:
        self._events = events

    @property
    def last_event_id(self) -> str | None:
        """The id of the last event received, as sent in ``Last-Event-ID``."""
        return self._events.last_event_id

    async def __aiter__(self) -> AsyncIterator[EnvelopeEventWebhook]:
        async for event in self._events:
            yield _org_event(event)

    async def raw(self) -> AsyncIterator[ServerSentEvent]:
        """The frames unvalidated: ``data`` is the exact JSON text the server sent (for byte-exact
        forwarding); consume either this or the stream itself, not both.
        """
        async for event in self._events:
            yield event
