"""Sync and async base clients (specs/26 §2.2).

Auth headers, retries, idempotency keys, error mapping, cursor pagination and SSE streams.

Resource attributes (``client.calls`` and friends, one class per tag in ``callmodal.resources``) live on
:class:`CallModal` and :class:`AsyncCallModal`.
"""

from __future__ import annotations

import asyncio
import os
import random
import time
import uuid
from collections.abc import Awaitable, Callable, Mapping
from functools import cached_property
from types import TracebackType
from typing import Any, TypeVar, overload

import httpx
from pydantic import BaseModel
from typing_extensions import Self

from ._errors import APIConnectionError, APITimeoutError, CallModalError, error_from_response
from ._pagination import AsyncCursorPage, SyncCursorPage
from ._streaming import AsyncEventStream, SyncEventStream
from ._transport import RetryPolicy, build_headers, retry_delay, should_retry, unwrap_envelope
from .resources import (
    Accounts,
    Agents,
    Analysis,
    Analytics,
    ApiKeys,
    AsyncAccounts,
    AsyncAgents,
    AsyncAnalysis,
    AsyncAnalytics,
    AsyncApiKeys,
    AsyncAuditLogs,
    AsyncBatches,
    AsyncBilling,
    AsyncCalls,
    AsyncCompliance,
    AsyncContacts,
    AsyncHealth,
    AsyncKnowledge,
    AsyncMemory,
    AsyncNumbers,
    AsyncOrg,
    AsyncPathways,
    AsyncPersonas,
    AsyncSms,
    AsyncTools,
    AsyncUsage,
    AsyncVoices,
    AsyncWebhooks,
    AsyncWidgets,
    AuditLogs,
    Batches,
    Billing,
    Calls,
    Compliance,
    Contacts,
    Health,
    Knowledge,
    Memory,
    Numbers,
    Org,
    Pathways,
    Personas,
    Sms,
    Tools,
    Usage,
    Voices,
    Webhooks,
    Widgets,
)

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT",
    "AsyncAPIClient",
    "AsyncCallModal",
    "CallModal",
    "SyncAPIClient",
    "unwrap_envelope",
]

T = TypeVar("T")

DEFAULT_BASE_URL = "https://api.callmodal.com"
DEFAULT_TIMEOUT = 30.0
API_KEY_ENV = "CALLMODAL_API_KEY"
BASE_URL_ENV = "CALLMODAL_BASE_URL"
_REDIRECT_MIN = 300
_REDIRECT_MAX = 400


def _clean_params(params: Mapping[str, Any] | None) -> dict[str, Any] | None:
    if params is None:
        return None
    return {key: value for key, value in params.items() if value is not None}


def _follow(allow_redirect: bool) -> Any:
    """Never follow the redirect a caller asked to receive; otherwise the ``httpx`` client decides."""
    return False if allow_redirect else httpx.USE_CLIENT_DEFAULT


def _cast(response: httpx.Response, cast_to: type[Any] | None) -> Any:
    if cast_to is httpx.Response:
        return response
    if cast_to is bytes:
        return response.content
    if cast_to is str:
        return response.text
    body = response.json() if response.content else None
    if isinstance(cast_to, type) and issubclass(cast_to, BaseModel):
        return cast_to.model_validate(body)
    return body


class _BaseClient:
    """State and decisions shared by both flavours; no I/O."""

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str | None,
        timeout: float | httpx.Timeout,
        max_retries: int,
        org_id: str | None,
        rng: random.Random | None,
    ) -> None:
        resolved_key = api_key if api_key is not None else os.environ.get(API_KEY_ENV)
        if not resolved_key:
            msg = f"No API key: pass api_key= or set the {API_KEY_ENV} environment variable."
            raise CallModalError(msg)
        if max_retries < 0:
            msg = "max_retries must be >= 0"
            raise ValueError(msg)
        self.api_key = resolved_key
        self.base_url = (base_url or os.environ.get(BASE_URL_ENV) or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.org_id = org_id
        self._policy = RetryPolicy(max_retries=max_retries)
        self._rng = rng if rng is not None else random.Random()  # noqa: S311 - backoff jitter, not crypto

    def __repr__(self) -> str:
        return f"{type(self).__name__}(base_url={self.base_url!r}, org_id={self.org_id!r})"

    def _url(self, path: str) -> str:
        if path.startswith(("http://", "https://")):
            return path
        return f"{self.base_url}/{path.lstrip('/')}"

    def _prepare_headers(
        self, method: str, idempotency_key: str | None, headers: Mapping[str, str] | None
    ) -> dict[str, str]:
        prepared = build_headers(self.api_key, self.org_id, headers)
        if idempotency_key is not None:
            prepared["Idempotency-Key"] = idempotency_key
        elif method.upper() == "POST":
            prepared["Idempotency-Key"] = str(uuid.uuid4())
        return prepared

    def _build_request(
        self,
        http: httpx.Client | httpx.AsyncClient,
        method: str,
        path: str,
        options: _RequestOptions,
    ) -> httpx.Request:
        return http.build_request(
            method,
            self._url(path),
            params=options.params,
            json=options.json,
            files=options.files,
            data=options.data,
            headers=options.headers,
            timeout=options.timeout if options.timeout is not None else self.timeout,
        )

    def _exception_delay(self, exc: httpx.TransportError, attempt: int) -> float:
        """The delay before retrying a transport failure; raises the mapped SDK error when out of retries."""
        error: APIConnectionError
        if isinstance(exc, httpx.TimeoutException):
            error = APITimeoutError()
        else:
            error = APIConnectionError(f"Connection error: {exc}" if str(exc) else "Connection error.")
        if attempt >= self.max_retries:
            raise error from exc
        return retry_delay(attempt, None, self._rng, self._policy)

    def _response_delay(
        self, response: httpx.Response, attempt: int, *, allow_redirect: bool = False
    ) -> float | None:
        """``None`` for a 2xx (or a 3xx when ``allow_redirect``), the retry delay for a retryable status, else
        raises the typed error.
        """
        if response.is_success or (allow_redirect and _REDIRECT_MIN <= response.status_code < _REDIRECT_MAX):
            return None
        error = error_from_response(response.status_code, response.headers, response.content)
        if attempt >= self.max_retries or not should_retry(response.status_code, error.code):
            raise error
        return retry_delay(attempt, response.headers, self._rng, self._policy)

    def _stream_delay(self, failures: int) -> float:
        return retry_delay(failures, None, self._rng, self._policy)


class _RequestOptions:
    __slots__ = ("data", "files", "headers", "json", "params", "timeout")

    def __init__(
        self,
        *,
        params: Mapping[str, Any] | None,
        json: Any,
        files: Any,
        data: Mapping[str, Any] | None,
        headers: dict[str, str],
        timeout: float | httpx.Timeout | None,
    ) -> None:
        self.params = _clean_params(params)
        self.json = json
        self.files = files
        self.data = data
        self.headers = headers
        self.timeout = timeout


class SyncAPIClient(_BaseClient):
    """Blocking client over ``httpx.Client``."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float | httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = 2,
        org_id: str | None = None,
        http_client: httpx.Client | None = None,
        *,
        _sleep: Callable[[float], None] | None = None,
        _rng: random.Random | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            org_id=org_id,
            rng=_rng,
        )
        self._owns_http = http_client is None
        self._http = http_client if http_client is not None else httpx.Client(timeout=timeout)
        self._sleep: Callable[[float], None] = _sleep if _sleep is not None else time.sleep

    def close(self) -> None:
        """Close the HTTP client when this SDK client created it."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def send(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        files: Any = None,
        data: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
        headers: Mapping[str, str] | None = None,
        timeout: float | httpx.Timeout | None = None,
        stream: bool = False,
        allow_redirect: bool = False,
    ) -> httpx.Response:
        """Send with retries and return the 2xx ``httpx.Response`` (unread when ``stream``).

        With ``allow_redirect`` a 3xx answer is returned as it is instead of raising; redirects are never
        followed for such a request, whatever the ``httpx`` client's own setting.
        """
        options = _RequestOptions(
            params=params,
            json=json,
            files=files,
            data=data,
            headers=self._prepare_headers(method, idempotency_key, headers),
            timeout=timeout,
        )
        attempt = 0
        while True:
            request = self._build_request(self._http, method, path, options)
            try:
                response = self._http.send(request, stream=stream, follow_redirects=_follow(allow_redirect))
            except httpx.TransportError as exc:
                delay = self._exception_delay(exc, attempt)
            else:
                if stream and not response.is_success:
                    response.read()
                checked = self._checked_delay(response, attempt, allow_redirect=allow_redirect)
                if checked is None:
                    return response
                delay = checked
            self._sleep(delay)
            attempt += 1

    def _checked_delay(
        self, response: httpx.Response, attempt: int, *, allow_redirect: bool = False
    ) -> float | None:
        try:
            delay = self._response_delay(response, attempt, allow_redirect=allow_redirect)
        except Exception:
            response.close()
            raise
        if delay is not None:
            response.close()
        return delay

    @overload
    def request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[T],
        params: Mapping[str, Any] | None = ...,
        json: Any = ...,
        files: Any = ...,
        data: Mapping[str, Any] | None = ...,
        idempotency_key: str | None = ...,
        headers: Mapping[str, str] | None = ...,
        timeout: float | httpx.Timeout | None = ...,
    ) -> T: ...

    @overload
    def request(
        self,
        method: str,
        path: str,
        *,
        cast_to: None = ...,
        params: Mapping[str, Any] | None = ...,
        json: Any = ...,
        files: Any = ...,
        data: Mapping[str, Any] | None = ...,
        idempotency_key: str | None = ...,
        headers: Mapping[str, str] | None = ...,
        timeout: float | httpx.Timeout | None = ...,
    ) -> Any: ...

    def request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[Any] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        files: Any = None,
        data: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
        headers: Mapping[str, str] | None = None,
        timeout: float | httpx.Timeout | None = None,
    ) -> Any:
        """Send and decode: JSON (``None`` for an empty body), ``bytes``, ``str``, or a pydantic model."""
        response = self.send(
            method,
            path,
            params=params,
            json=json,
            files=files,
            data=data,
            idempotency_key=idempotency_key,
            headers=headers,
            timeout=timeout,
        )
        return _cast(response, cast_to)

    @overload
    def get_page(
        self, path: str, *, item_type: type[T], params: Mapping[str, Any] | None = ...
    ) -> SyncCursorPage[T]: ...

    @overload
    def get_page(
        self, path: str, *, item_type: None = ..., params: Mapping[str, Any] | None = ...
    ) -> SyncCursorPage[Any]: ...

    def get_page(
        self, path: str, *, item_type: type[Any] | None = None, params: Mapping[str, Any] | None = None
    ) -> SyncCursorPage[Any]:
        """The first page of an envelope cursor list (specs/31 §2); iterate it to walk every page."""

        def fetch(page_params: dict[str, Any]) -> Any:
            return self.request("GET", path, params=page_params)

        query = _clean_params(params) or {}
        return SyncCursorPage.first(fetch, query, item_type)

    def stream_events(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        last_event_id: str | None = None,
    ) -> SyncEventStream:
        """Server-sent events from ``path`` with ``Last-Event-ID`` resume after a dropped connection."""

        def open_stream(headers: Mapping[str, str]) -> httpx.Response:
            return self.send("GET", path, params=params, headers=headers, stream=True)

        return SyncEventStream(
            open_stream,
            max_retries=self.max_retries,
            delay=self._stream_delay,
            sleep=self._sleep,
            last_event_id=last_event_id,
        )


class AsyncAPIClient(_BaseClient):
    """Asyncio client over ``httpx.AsyncClient``."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float | httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = 2,
        org_id: str | None = None,
        http_client: httpx.AsyncClient | None = None,
        *,
        _sleep: Callable[[float], Awaitable[None]] | None = None,
        _rng: random.Random | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            org_id=org_id,
            rng=_rng,
        )
        self._owns_http = http_client is None
        self._http = http_client if http_client is not None else httpx.AsyncClient(timeout=timeout)
        self._sleep: Callable[[float], Awaitable[None]] = _sleep if _sleep is not None else asyncio.sleep

    async def close(self) -> None:
        """Close the HTTP client when this SDK client created it."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close()

    async def send(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        files: Any = None,
        data: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
        headers: Mapping[str, str] | None = None,
        timeout: float | httpx.Timeout | None = None,
        stream: bool = False,
        allow_redirect: bool = False,
    ) -> httpx.Response:
        """Send with retries and return the 2xx ``httpx.Response`` (unread when ``stream``).

        With ``allow_redirect`` a 3xx answer is returned as it is instead of raising; redirects are never
        followed for such a request, whatever the ``httpx`` client's own setting.
        """
        options = _RequestOptions(
            params=params,
            json=json,
            files=files,
            data=data,
            headers=self._prepare_headers(method, idempotency_key, headers),
            timeout=timeout,
        )
        attempt = 0
        while True:
            request = self._build_request(self._http, method, path, options)
            try:
                response = await self._http.send(
                    request, stream=stream, follow_redirects=_follow(allow_redirect)
                )
            except httpx.TransportError as exc:
                delay = self._exception_delay(exc, attempt)
            else:
                if stream and not response.is_success:
                    await response.aread()
                checked = await self._checked_delay(response, attempt, allow_redirect=allow_redirect)
                if checked is None:
                    return response
                delay = checked
            await self._sleep(delay)
            attempt += 1

    async def _checked_delay(
        self, response: httpx.Response, attempt: int, *, allow_redirect: bool = False
    ) -> float | None:
        try:
            delay = self._response_delay(response, attempt, allow_redirect=allow_redirect)
        except Exception:
            await response.aclose()
            raise
        if delay is not None:
            await response.aclose()
        return delay

    @overload
    async def request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[T],
        params: Mapping[str, Any] | None = ...,
        json: Any = ...,
        files: Any = ...,
        data: Mapping[str, Any] | None = ...,
        idempotency_key: str | None = ...,
        headers: Mapping[str, str] | None = ...,
        timeout: float | httpx.Timeout | None = ...,
    ) -> T: ...

    @overload
    async def request(
        self,
        method: str,
        path: str,
        *,
        cast_to: None = ...,
        params: Mapping[str, Any] | None = ...,
        json: Any = ...,
        files: Any = ...,
        data: Mapping[str, Any] | None = ...,
        idempotency_key: str | None = ...,
        headers: Mapping[str, str] | None = ...,
        timeout: float | httpx.Timeout | None = ...,
    ) -> Any: ...

    async def request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[Any] | None = None,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        files: Any = None,
        data: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
        headers: Mapping[str, str] | None = None,
        timeout: float | httpx.Timeout | None = None,
    ) -> Any:
        """Send and decode: JSON (``None`` for an empty body), ``bytes``, ``str``, or a pydantic model."""
        response = await self.send(
            method,
            path,
            params=params,
            json=json,
            files=files,
            data=data,
            idempotency_key=idempotency_key,
            headers=headers,
            timeout=timeout,
        )
        return _cast(response, cast_to)

    @overload
    async def get_page(
        self, path: str, *, item_type: type[T], params: Mapping[str, Any] | None = ...
    ) -> AsyncCursorPage[T]: ...

    @overload
    async def get_page(
        self, path: str, *, item_type: None = ..., params: Mapping[str, Any] | None = ...
    ) -> AsyncCursorPage[Any]: ...

    async def get_page(
        self, path: str, *, item_type: type[Any] | None = None, params: Mapping[str, Any] | None = None
    ) -> AsyncCursorPage[Any]:
        """The first page of an envelope cursor list (specs/31 §2); ``async for`` walks every page."""

        async def fetch(page_params: dict[str, Any]) -> Any:
            return await self.request("GET", path, params=page_params)

        query = _clean_params(params) or {}
        return await AsyncCursorPage.first(fetch, query, item_type)

    def stream_events(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        last_event_id: str | None = None,
    ) -> AsyncEventStream:
        """Server-sent events from ``path`` with ``Last-Event-ID`` resume after a dropped connection."""

        async def open_stream(headers: Mapping[str, str]) -> httpx.Response:
            return await self.send("GET", path, params=params, headers=headers, stream=True)

        return AsyncEventStream(
            open_stream,
            max_retries=self.max_retries,
            delay=self._stream_delay,
            sleep=self._sleep,
            last_event_id=last_event_id,
        )


class CallModal(SyncAPIClient):
    """The CallModal API client (blocking)."""

    @cached_property
    def calls(self) -> Calls:
        """Calls: send, list, inspect, control, stream."""
        return Calls(self)

    @cached_property
    def batches(self) -> Batches:
        """Batch campaigns."""
        return Batches(self)

    @cached_property
    def pathways(self) -> Pathways:
        """Conversational Pathways (``.folders``, ``.versions``, ``.tests``, ``.simulations``)."""
        return Pathways(self)

    @cached_property
    def personas(self) -> Personas:
        """Personas."""
        return Personas(self)

    @cached_property
    def agents(self) -> Agents:
        """Agents (``.versions``, ``.experiments``)."""
        return Agents(self)

    @cached_property
    def tools(self) -> Tools:
        """Custom tools."""
        return Tools(self)

    @cached_property
    def knowledge(self) -> Knowledge:
        """Knowledge bases (``.documents``, ``.vectors`` for the legacy vector stores)."""
        return Knowledge(self)

    @cached_property
    def voices(self) -> Voices:
        """Voices, cloning and speech (``.samples``, ``.settings``)."""
        return Voices(self)

    @cached_property
    def numbers(self) -> Numbers:
        """Phone numbers (``.pools``, ``.inbound``)."""
        return Numbers(self)

    @cached_property
    def accounts(self) -> Accounts:
        """BYO Telnyx accounts."""
        return Accounts(self)

    @cached_property
    def sms(self) -> Sms:
        """SMS (``.conversations``, ``.brands``, ``.campaigns``, ``.tollfree_verifications``)."""
        return Sms(self)

    @cached_property
    def widgets(self) -> Widgets:
        """Web widgets (``.threads``) and the visitor API."""
        return Widgets(self)

    @cached_property
    def memory(self) -> Memory:
        """Cross-channel memory."""
        return Memory(self)

    @cached_property
    def contacts(self) -> Contacts:
        """Contacts."""
        return Contacts(self)

    @cached_property
    def analysis(self) -> Analysis:
        """Post-call analysis set-up (``.dispositions``, ``.citation_schemas``, ``.evals``)."""
        return Analysis(self)

    @cached_property
    def compliance(self) -> Compliance:
        """Compliance (``.dnc``)."""
        return Compliance(self)

    @cached_property
    def webhooks(self) -> Webhooks:
        """Webhooks (``.endpoints``, ``.deliveries``) and the org event stream (``.events``)."""
        return Webhooks(self)

    @cached_property
    def billing(self) -> Billing:
        """Billing: credits, invoices, plans, subscriptions."""
        return Billing(self)

    @cached_property
    def usage(self) -> Usage:
        """Metered usage."""
        return Usage(self)

    @cached_property
    def analytics(self) -> Analytics:
        """Call and spend analytics."""
        return Analytics(self)

    @cached_property
    def org(self) -> Org:
        """The org (``.members``, ``.invitations``, ``.secrets``, ``.settings``, ``.sso``, ``.llm_provider``,
        ``.sub_accounts``).
        """
        return Org(self)

    @cached_property
    def api_keys(self) -> ApiKeys:
        """API keys (``.agent_onboarding``)."""
        return ApiKeys(self)

    @cached_property
    def audit_logs(self) -> AuditLogs:
        """Audit logs."""
        return AuditLogs(self)

    @cached_property
    def health(self) -> Health:
        """API health (no authentication needed)."""
        return Health(self)


class AsyncCallModal(AsyncAPIClient):
    """The CallModal API client (asyncio)."""

    @cached_property
    def calls(self) -> AsyncCalls:
        """Calls: send, list, inspect, control, stream."""
        return AsyncCalls(self)

    @cached_property
    def batches(self) -> AsyncBatches:
        """Batch campaigns."""
        return AsyncBatches(self)

    @cached_property
    def pathways(self) -> AsyncPathways:
        """Conversational Pathways (``.folders``, ``.versions``, ``.tests``, ``.simulations``)."""
        return AsyncPathways(self)

    @cached_property
    def personas(self) -> AsyncPersonas:
        """Personas."""
        return AsyncPersonas(self)

    @cached_property
    def agents(self) -> AsyncAgents:
        """Agents (``.versions``, ``.experiments``)."""
        return AsyncAgents(self)

    @cached_property
    def tools(self) -> AsyncTools:
        """Custom tools."""
        return AsyncTools(self)

    @cached_property
    def knowledge(self) -> AsyncKnowledge:
        """Knowledge bases (``.documents``, ``.vectors`` for the legacy vector stores)."""
        return AsyncKnowledge(self)

    @cached_property
    def voices(self) -> AsyncVoices:
        """Voices, cloning and speech (``.samples``, ``.settings``)."""
        return AsyncVoices(self)

    @cached_property
    def numbers(self) -> AsyncNumbers:
        """Phone numbers (``.pools``, ``.inbound``)."""
        return AsyncNumbers(self)

    @cached_property
    def accounts(self) -> AsyncAccounts:
        """BYO Telnyx accounts."""
        return AsyncAccounts(self)

    @cached_property
    def sms(self) -> AsyncSms:
        """SMS (``.conversations``, ``.brands``, ``.campaigns``, ``.tollfree_verifications``)."""
        return AsyncSms(self)

    @cached_property
    def widgets(self) -> AsyncWidgets:
        """Web widgets (``.threads``) and the visitor API."""
        return AsyncWidgets(self)

    @cached_property
    def memory(self) -> AsyncMemory:
        """Cross-channel memory."""
        return AsyncMemory(self)

    @cached_property
    def contacts(self) -> AsyncContacts:
        """Contacts."""
        return AsyncContacts(self)

    @cached_property
    def analysis(self) -> AsyncAnalysis:
        """Post-call analysis set-up (``.dispositions``, ``.citation_schemas``, ``.evals``)."""
        return AsyncAnalysis(self)

    @cached_property
    def compliance(self) -> AsyncCompliance:
        """Compliance (``.dnc``)."""
        return AsyncCompliance(self)

    @cached_property
    def webhooks(self) -> AsyncWebhooks:
        """Webhooks (``.endpoints``, ``.deliveries``) and the org event stream (``.events``)."""
        return AsyncWebhooks(self)

    @cached_property
    def billing(self) -> AsyncBilling:
        """Billing: credits, invoices, plans, subscriptions."""
        return AsyncBilling(self)

    @cached_property
    def usage(self) -> AsyncUsage:
        """Metered usage."""
        return AsyncUsage(self)

    @cached_property
    def analytics(self) -> AsyncAnalytics:
        """Call and spend analytics."""
        return AsyncAnalytics(self)

    @cached_property
    def org(self) -> AsyncOrg:
        """The org (``.members``, ``.invitations``, ``.secrets``, ``.settings``, ``.sso``, ``.llm_provider``,
        ``.sub_accounts``).
        """
        return AsyncOrg(self)

    @cached_property
    def api_keys(self) -> AsyncApiKeys:
        """API keys (``.agent_onboarding``)."""
        return AsyncApiKeys(self)

    @cached_property
    def audit_logs(self) -> AsyncAuditLogs:
        """Audit logs."""
        return AsyncAuditLogs(self)

    @cached_property
    def health(self) -> AsyncHealth:
        """API health (no authentication needed)."""
        return AsyncHealth(self)
