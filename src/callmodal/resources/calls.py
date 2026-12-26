"""``client.calls``: send, list, inspect, control and stream calls (specs/26 §2.2; specs/05, specs/19 §9)."""

from __future__ import annotations

import builtins
from collections.abc import Callable
from typing import Any, Literal, overload

import httpx

from callmodal._operations import operation
from callmodal._pagination import AsyncCallList, SyncCallList
from callmodal._streaming import AsyncCallEventStream, CallEventStream
from callmodal.models import (
    ActiveCallsResponse,
    AnalyzeResponse,
    BatchAnalyzeStarted,
    BatchAnalyzeView,
    CallControlResponse,
    CallEventsResponse,
    CallListResponse,
    CallObject,
    MemoryChangeView,
    RecordingResponse,
    SendCallResponse,
    StopActiveCallsResponse,
    StopCallResponse,
    TranscriptResponse,
    TranscriptTokenResponse,
)

from ._base import (
    AsyncResource,
    Req,
    SyncResource,
    Timeout,
    data_list,
    fields,
    model,
    optional_body,
    path,
    text,
)

__all__ = ["AsyncCalls", "Calls"]

TextFormat = Literal["text", "srt", "vtt"]
TranscriptFormat = Literal["json", "text", "srt", "vtt"]


def _list(params: dict[str, Any]) -> Req[CallListResponse]:
    return Req("GET", "/v1/calls", model(CallListResponse), params=params)


def _send(values: dict[str, Any], encrypted_key: str | None) -> Req[SendCallResponse]:
    headers = {"encrypted_key": encrypted_key} if encrypted_key is not None else None
    return Req("POST", "/v1/calls", model(SendCallResponse), json=fields(values), headers=headers)


def _active() -> Req[ActiveCallsResponse]:
    return Req("GET", "/v1/calls/active", model(ActiveCallsResponse))


def _stop_active(values: dict[str, Any]) -> Req[StopActiveCallsResponse]:
    return Req("POST", "/v1/calls/active/stop", model(StopActiveCallsResponse), json=optional_body(values))


def _analyze_batch(values: dict[str, Any]) -> Req[BatchAnalyzeStarted]:
    return Req("POST", "/v1/calls/analyze", model(BatchAnalyzeStarted), json=fields(values))


def _analyze_batch_get(analysis_id: str) -> Req[BatchAnalyzeView]:
    return Req("GET", path("/v1/calls/analyze/{id}", id=analysis_id), model(BatchAnalyzeView))


def _export(params: dict[str, Any]) -> Req[str]:
    return Req("GET", "/v1/calls/export", text, params=fields(params))


def _get(call_id: str) -> Req[CallObject]:
    return Req("GET", path("/v1/calls/{id}", id=call_id), model(CallObject))


def _analyze(call_id: str, values: dict[str, Any]) -> Req[AnalyzeResponse]:
    return Req(
        "POST", path("/v1/calls/{id}/analyze", id=call_id), model(AnalyzeResponse), json=fields(values)
    )


def _control(call_id: str, values: dict[str, Any]) -> Req[CallControlResponse]:
    url = path("/v1/calls/{id}/control", id=call_id)
    return Req("POST", url, model(CallControlResponse), json=fields(values))


def _events_list(call_id: str, params: dict[str, Any]) -> Req[CallEventsResponse]:
    return Req(
        "GET", path("/v1/calls/{id}/events", id=call_id), model(CallEventsResponse), params=fields(params)
    )


def _events_path(call_id: str) -> str:
    return path("/v1/calls/{id}/events/stream", id=call_id)


def _recording(call_id: str, params: dict[str, Any]) -> Req[RecordingResponse]:
    url = path("/v1/calls/{id}/recording", id=call_id)
    return Req("GET", url, model(RecordingResponse), params=fields(params))


def _stop(call_id: str) -> Req[StopCallResponse]:
    return Req("POST", path("/v1/calls/{id}/stop", id=call_id), model(StopCallResponse))


def _parse_transcript(fmt: TranscriptFormat) -> Callable[[httpx.Response], TranscriptResponse | str]:
    parse_json = model(TranscriptResponse)

    def parse(response: httpx.Response) -> TranscriptResponse | str:
        return parse_json(response) if fmt == "json" else response.text

    return parse


def _transcript(call_id: str, fmt: TranscriptFormat) -> Req[TranscriptResponse | str]:
    url = path("/v1/calls/{id}/transcript", id=call_id)
    return Req("GET", url, _parse_transcript(fmt), params={"format": fmt})


def _transcript_token(call_id: str) -> Req[TranscriptTokenResponse]:
    url = path("/v1/calls/{id}/transcript/token", id=call_id)
    return Req("POST", url, model(TranscriptTokenResponse))


def _memory_changes(call_id: str) -> Req[builtins.list[MemoryChangeView]]:
    url = path("/v1/calls/{call_id}/memory_changes", call_id=call_id)
    return Req("GET", url, data_list(MemoryChangeView))


class Calls(SyncResource):
    """Calls (blocking). Body fields and filters are the API's names (``from_`` for ``from``)."""

    @operation("calls_list")
    def list(self, **params: Any) -> SyncCallList:
        """Iterate matching calls (``limit`` = page size); ``.first_page()`` carries ``total_count``."""
        return SyncCallList(lambda query: self._call(_list(query)), fields(params))

    @operation("calls_send")
    def send(
        self,
        *,
        encrypted_key: str | None = None,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> SendCallResponse:
        """Start an outbound call (Send Call parameters); ``encrypted_key`` selects a BYO Telnyx account."""
        return self._call(_send(body, encrypted_key), idempotency_key, timeout)

    @operation("calls_active")
    def active(self, *, timeout: Timeout = None) -> ActiveCallsResponse:
        """Calls in progress."""
        return self._call(_active(), timeout=timeout)

    @operation("calls_stop_active")
    def stop_active(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> StopActiveCallsResponse:
        """Stop every active call (optionally filtered)."""
        return self._call(_stop_active(body), idempotency_key, timeout)

    @operation("calls_analyze_batch")
    def analyze_batch(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchAnalyzeStarted:
        """Analyse many calls with one question set."""
        return self._call(_analyze_batch(body), idempotency_key, timeout)

    @operation("calls_analyze_batch_get")
    def analyze_batch_get(self, analysis_id: str, *, timeout: Timeout = None) -> BatchAnalyzeView:
        """Progress and answers of a batch analysis."""
        return self._call(_analyze_batch_get(analysis_id), timeout=timeout)

    @operation("calls_export")
    def export(self, *, timeout: Timeout = None, **params: Any) -> str:
        """Matching calls as CSV text."""
        return self._call(_export(params), timeout=timeout)

    @operation("calls_get")
    def get(self, call_id: str, *, timeout: Timeout = None) -> CallObject:
        """The Call Object (specs/19 §3)."""
        return self._call(_get(call_id), timeout=timeout)

    @operation("calls_analyze")
    def analyze(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AnalyzeResponse:
        """Answer questions about one call."""
        return self._call(_analyze(call_id, body), idempotency_key, timeout)

    @operation("calls_control")
    def control(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CallControlResponse:
        """Steer a live call: ``type`` = ``say`` | ``inject_context`` | ``transfer`` | ``takeover``."""
        return self._call(_control(call_id, body), idempotency_key, timeout)

    @operation("calls_events")
    def events_list(self, call_id: str, *, timeout: Timeout = None, **params: Any) -> CallEventsResponse:
        """A page of the stored event log (``after_seq``, ``limit``, ``category``)."""
        return self._call(_events_list(call_id, params), timeout=timeout)

    @operation("calls_events_stream")
    def events(self, call_id: str, *, last_event_id: str | None = None) -> CallEventStream:
        """Live events over SSE, resuming after ``last_event_id`` (an event ``seq``)."""
        return CallEventStream(self._client.stream_events(_events_path(call_id), last_event_id=last_event_id))

    @operation("calls_recording")
    def recording(self, call_id: str, *, timeout: Timeout = None, **params: Any) -> RecordingResponse:
        """A signed recording URL (``format``, ``channel``)."""
        return self._call(_recording(call_id, params), timeout=timeout)

    @operation("calls_stop")
    def stop(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> StopCallResponse:
        """Hang up a call."""
        return self._call(_stop(call_id), idempotency_key, timeout)

    @overload
    def transcript(
        self, call_id: str, *, format: Literal["json"] = ..., timeout: Timeout = ...
    ) -> TranscriptResponse: ...

    @overload
    def transcript(self, call_id: str, *, format: TextFormat, timeout: Timeout = ...) -> str: ...

    @operation("calls_transcript")
    def transcript(
        self,
        call_id: str,
        *,
        format: TranscriptFormat = "json",
        timeout: Timeout = None,
    ) -> TranscriptResponse | str:
        """The transcript: a model for ``json``, text for ``text`` / ``srt`` / ``vtt``."""
        return self._call(_transcript(call_id, format), timeout=timeout)

    @operation("calls_transcript_token")
    def transcript_token(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> TranscriptTokenResponse:
        """A short-lived token for the live transcript WebSocket."""
        return self._call(_transcript_token(call_id), idempotency_key, timeout)

    @operation("calls_memory_changes")
    def memory_changes(self, call_id: str, *, timeout: Timeout = None) -> builtins.list[MemoryChangeView]:
        """Every memory change the call made, oldest first."""
        return self._call(_memory_changes(call_id), timeout=timeout)


class AsyncCalls(AsyncResource):
    """Calls (asyncio). Body fields and filters are the API's names (``from_`` for ``from``)."""

    @operation("calls_list", flavour="async")
    def list(self, **params: Any) -> AsyncCallList:
        """``async for`` over matching calls (``limit`` = page size); ``await .first_page()`` too."""
        return AsyncCallList(lambda query: self._call(_list(query)), fields(params))

    @operation("calls_send")
    async def send(
        self,
        *,
        encrypted_key: str | None = None,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> SendCallResponse:
        """Start an outbound call (Send Call parameters); ``encrypted_key`` selects a BYO Telnyx account."""
        return await self._call(_send(body, encrypted_key), idempotency_key, timeout)

    @operation("calls_active")
    async def active(self, *, timeout: Timeout = None) -> ActiveCallsResponse:
        """Calls in progress."""
        return await self._call(_active(), timeout=timeout)

    @operation("calls_stop_active")
    async def stop_active(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> StopActiveCallsResponse:
        """Stop every active call (optionally filtered)."""
        return await self._call(_stop_active(body), idempotency_key, timeout)

    @operation("calls_analyze_batch")
    async def analyze_batch(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchAnalyzeStarted:
        """Analyse many calls with one question set."""
        return await self._call(_analyze_batch(body), idempotency_key, timeout)

    @operation("calls_analyze_batch_get")
    async def analyze_batch_get(self, analysis_id: str, *, timeout: Timeout = None) -> BatchAnalyzeView:
        """Progress and answers of a batch analysis."""
        return await self._call(_analyze_batch_get(analysis_id), timeout=timeout)

    @operation("calls_export")
    async def export(self, *, timeout: Timeout = None, **params: Any) -> str:
        """Matching calls as CSV text."""
        return await self._call(_export(params), timeout=timeout)

    @operation("calls_get")
    async def get(self, call_id: str, *, timeout: Timeout = None) -> CallObject:
        """The Call Object (specs/19 §3)."""
        return await self._call(_get(call_id), timeout=timeout)

    @operation("calls_analyze")
    async def analyze(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AnalyzeResponse:
        """Answer questions about one call."""
        return await self._call(_analyze(call_id, body), idempotency_key, timeout)

    @operation("calls_control")
    async def control(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CallControlResponse:
        """Steer a live call: ``type`` = ``say`` | ``inject_context`` | ``transfer`` | ``takeover``."""
        return await self._call(_control(call_id, body), idempotency_key, timeout)

    @operation("calls_events")
    async def events_list(
        self, call_id: str, *, timeout: Timeout = None, **params: Any
    ) -> CallEventsResponse:
        """A page of the stored event log (``after_seq``, ``limit``, ``category``)."""
        return await self._call(_events_list(call_id, params), timeout=timeout)

    @operation("calls_events_stream", flavour="async")
    def events(self, call_id: str, *, last_event_id: str | None = None) -> AsyncCallEventStream:
        """Live events over SSE (``async for``), resuming after ``last_event_id`` (an event ``seq``)."""
        stream = self._client.stream_events(_events_path(call_id), last_event_id=last_event_id)
        return AsyncCallEventStream(stream)

    @operation("calls_recording")
    async def recording(self, call_id: str, *, timeout: Timeout = None, **params: Any) -> RecordingResponse:
        """A signed recording URL (``format``, ``channel``)."""
        return await self._call(_recording(call_id, params), timeout=timeout)

    @operation("calls_stop")
    async def stop(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> StopCallResponse:
        """Hang up a call."""
        return await self._call(_stop(call_id), idempotency_key, timeout)

    @overload
    async def transcript(
        self, call_id: str, *, format: Literal["json"] = ..., timeout: Timeout = ...
    ) -> TranscriptResponse: ...

    @overload
    async def transcript(self, call_id: str, *, format: TextFormat, timeout: Timeout = ...) -> str: ...

    @operation("calls_transcript")
    async def transcript(
        self,
        call_id: str,
        *,
        format: TranscriptFormat = "json",
        timeout: Timeout = None,
    ) -> TranscriptResponse | str:
        """The transcript: a model for ``json``, text for ``text`` / ``srt`` / ``vtt``."""
        return await self._call(_transcript(call_id, format), timeout=timeout)

    @operation("calls_transcript_token")
    async def transcript_token(
        self, call_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> TranscriptTokenResponse:
        """A short-lived token for the live transcript WebSocket."""
        return await self._call(_transcript_token(call_id), idempotency_key, timeout)

    @operation("calls_memory_changes")
    async def memory_changes(
        self, call_id: str, *, timeout: Timeout = None
    ) -> builtins.list[MemoryChangeView]:
        """Every memory change the call made, oldest first."""
        return await self._call(_memory_changes(call_id), timeout=timeout)
