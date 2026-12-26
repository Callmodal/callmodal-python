"""Plumbing shared by every resource class (specs/26 §2.2).

A resource module describes each operation once, as a flavour-free builder returning a :class:`Req` (one
request plus the parser of its 2xx answer) or a :class:`PageReq` (an envelope cursor list). The sync and async
twins of a method only differ in how they run that description (:meth:`SyncResource._call` and
:meth:`AsyncResource._call`).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Generic, TypeVar
from urllib.parse import quote

import httpx
from pydantic import BaseModel, TypeAdapter

from callmodal._errors import CallModalError
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal._transport import unwrap_envelope

if TYPE_CHECKING:
    from callmodal._client import AsyncAPIClient, SyncAPIClient

__all__ = [
    "AUDIO_ACCEPT",
    "AsyncResource",
    "PageReq",
    "Req",
    "SyncResource",
    "Timeout",
    "adapted",
    "binary",
    "data",
    "data_list",
    "fields",
    "legacy_adapted",
    "location",
    "model",
    "optional_body",
    "path",
    "text",
    "visitor_headers",
]

T = TypeVar("T")
M = TypeVar("M", bound=BaseModel)

Timeout = float | httpx.Timeout | None

# Audio operations pick the format from the body (``output_format`` / ``response_format``), not from Accept.
AUDIO_ACCEPT: Mapping[str, str] = {"Accept": "*/*"}


@dataclass(frozen=True)
class Req(Generic[T]):
    """One request and the parser of its successful response."""

    method: str
    path: str
    parse: Callable[[httpx.Response], T]
    params: Mapping[str, Any] | None = None
    json: Any = None
    files: Any = None
    data: Mapping[str, Any] | None = None
    headers: Mapping[str, str] | None = None
    # A 3xx answer is the result (``Location`` read by the parser), never followed.
    redirect: bool = False

    def send_options(self, idempotency_key: str | None, timeout: Timeout) -> dict[str, Any]:
        """Keyword arguments of the base client's ``send``."""
        return {
            "params": self.params,
            "json": self.json,
            "files": self.files,
            "data": self.data,
            "headers": self.headers,
            "idempotency_key": idempotency_key,
            "timeout": timeout,
            "allow_redirect": self.redirect,
        }


@dataclass(frozen=True)
class PageReq(Generic[T]):
    """The first page of an envelope cursor list (specs/31 §2) and the type of its items."""

    path: str
    item_type: type[T]
    params: Mapping[str, Any] = field(default_factory=dict)


def path(template: str, **values: object) -> str:
    """``template`` with each ``{name}`` replaced by its URL-quoted value (``/`` included)."""
    return template.format(**{key: quote(str(value), safe="") for key, value in values.items()})


def _wire_name(key: str) -> str:
    """``from_`` → ``from``: a trailing underscore lets callers pass API names that are Python keywords."""
    return key[:-1] if key.endswith("_") and len(key) > 1 else key


def _jsonable(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", exclude_unset=True, by_alias=True)
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [_jsonable(item) for item in value]
    return value


def fields(values: Mapping[str, Any]) -> dict[str, Any]:
    """Keyword arguments as API fields: wire names, pydantic models dumped; ``None`` values are kept."""
    return {_wire_name(key): _jsonable(value) for key, value in values.items()}


def optional_body(values: Mapping[str, Any]) -> dict[str, Any] | None:
    """The JSON body of an operation whose body may be omitted: ``None`` when no field was passed."""
    return fields(values) if values else None


def _json(response: httpx.Response) -> Any:
    return response.json() if response.content else None


def model(cls: type[M]) -> Callable[[httpx.Response], M]:
    """Parse a legacy (bare JSON) body as ``cls``."""

    def parse(response: httpx.Response) -> M:
        return cls.model_validate(_json(response))

    return parse


def data(cls: type[M]) -> Callable[[httpx.Response], M]:
    """Parse ``data`` of an envelope body (specs/31 §1) as ``cls``."""

    def parse(response: httpx.Response) -> M:
        return cls.model_validate(unwrap_envelope(_json(response)))

    return parse


def data_list(cls: type[M]) -> Callable[[httpx.Response], list[M]]:
    """Parse ``data`` of an envelope body as a list of ``cls``."""

    def parse(response: httpx.Response) -> list[M]:
        items = unwrap_envelope(_json(response))
        return [cls.model_validate(item) for item in (items if isinstance(items, list) else [])]

    return parse


def adapted(adapter: TypeAdapter[T]) -> Callable[[httpx.Response], T]:
    """Parse ``data`` of an envelope body with ``adapter`` (a union or an optional model)."""

    def parse(response: httpx.Response) -> T:
        return adapter.validate_python(unwrap_envelope(_json(response)))

    return parse


def legacy_adapted(adapter: TypeAdapter[T]) -> Callable[[httpx.Response], T]:
    """Parse a legacy (bare JSON) body with ``adapter`` (a union of the answers of several 2xx statuses)."""

    def parse(response: httpx.Response) -> T:
        return adapter.validate_python(_json(response))

    return parse


def location(response: httpx.Response) -> str:
    """The ``Location`` header of a redirect answer (a presigned download URL)."""
    url: str | None = response.headers.get("location")
    if not url:
        msg = f"Expected a redirect with a Location header, got HTTP {response.status_code} without one."
        raise CallModalError(msg)
    return url


def text(response: httpx.Response) -> str:
    """The body as text (CSV, subtitles, plain transcripts)."""
    return response.text


def binary(response: httpx.Response) -> bytes:
    """The raw body (rendered audio)."""
    return response.content


def visitor_headers(session_token: str, origin: str) -> dict[str, str]:
    """Headers of a widget visitor request: the session token replaces the API key as the bearer."""
    return {"Authorization": f"Bearer {session_token}", "Origin": origin}


class SyncResource:
    """Base of the blocking resource classes."""

    def __init__(self, client: SyncAPIClient) -> None:
        self._client = client

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"

    def _call(self, req: Req[T], idempotency_key: str | None = None, timeout: Timeout = None) -> T:
        response = self._client.send(req.method, req.path, **req.send_options(idempotency_key, timeout))
        return req.parse(response)

    def _page(self, req: PageReq[T]) -> SyncCursorPage[T]:
        return self._client.get_page(req.path, item_type=req.item_type, params=req.params)


class AsyncResource:
    """Base of the asyncio resource classes."""

    def __init__(self, client: AsyncAPIClient) -> None:
        self._client = client

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"

    async def _call(self, req: Req[T], idempotency_key: str | None = None, timeout: Timeout = None) -> T:
        response = await self._client.send(req.method, req.path, **req.send_options(idempotency_key, timeout))
        return req.parse(response)

    async def _page(self, req: PageReq[T]) -> AsyncCursorPage[T]:
        return await self._client.get_page(req.path, item_type=req.item_type, params=req.params)
