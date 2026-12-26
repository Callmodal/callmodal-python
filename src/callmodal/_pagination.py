"""Cursor pages of envelope list endpoints (specs/31 §2) and the legacy call list.

A list body is ``{"data": [...], "errors": null, "pagination": {"next_cursor": ..., "has_more": bool}}``.
Iterating a page yields every item of it and of each following page, re-requesting with ``cursor=next_cursor``
and the other query parameters unchanged.

The legacy ``GET /v1/calls`` answers ``{"calls": [...], "next_cursor": ..., "total_count": ...}``;
:class:`SyncCallList` / :class:`AsyncCallList` walk it the same way, lazily (no request until iterated).
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Mapping
from typing import Any, Generic, TypeVar

from pydantic import BaseModel

from .models import CallListItem, CallListResponse

__all__ = ["AsyncCallList", "AsyncCursorPage", "SyncCallList", "SyncCursorPage"]

T = TypeVar("T")

SyncFetch = Callable[[dict[str, Any]], Any]
AsyncFetch = Callable[[dict[str, Any]], Awaitable[Any]]
SyncCallFetch = Callable[[dict[str, Any]], CallListResponse]
AsyncCallFetch = Callable[[dict[str, Any]], Awaitable[CallListResponse]]


def _parse_items(body: Any, item_type: type[Any] | None) -> list[Any]:
    raw = body.get("data") if isinstance(body, Mapping) else None
    items = list(raw) if isinstance(raw, list) else []
    if isinstance(item_type, type) and issubclass(item_type, BaseModel):
        return [item_type.model_validate(item) for item in items]
    return items


def _parse_cursor(body: Any) -> tuple[bool, str | None]:
    pagination = body.get("pagination") if isinstance(body, Mapping) else None
    if not isinstance(pagination, Mapping):
        return False, None
    cursor = pagination.get("next_cursor")
    next_cursor = cursor if isinstance(cursor, str) and cursor else None
    return bool(pagination.get("has_more")) and next_cursor is not None, next_cursor


class _PageBase(Generic[T]):
    def __init__(self, body: Any, params: dict[str, Any], item_type: type[Any] | None) -> None:
        self.data: list[T] = _parse_items(body, item_type)
        self.has_more, self.next_cursor = _parse_cursor(body)
        self._params = params
        self._item_type = item_type

    def _next_params(self) -> dict[str, Any] | None:
        if not self.has_more or self.next_cursor is None:
            return None
        return {**self._params, "cursor": self.next_cursor}

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(items={len(self.data)}, has_more={self.has_more}, "
            f"next_cursor={self.next_cursor!r})"
        )


class SyncCursorPage(_PageBase[T]):
    """One page; ``for item in page`` walks every following page too."""

    def __init__(
        self, body: Any, *, fetch: SyncFetch, params: dict[str, Any], item_type: type[Any] | None
    ) -> None:
        super().__init__(body, params, item_type)
        self._fetch = fetch

    @classmethod
    def first(
        cls, fetch: SyncFetch, params: dict[str, Any], item_type: type[Any] | None
    ) -> SyncCursorPage[T]:
        """Fetch the first page with ``params``."""
        return cls(fetch(dict(params)), fetch=fetch, params=params, item_type=item_type)

    def next_page(self) -> SyncCursorPage[T] | None:
        """The following page, or ``None`` on the last one."""
        params = self._next_params()
        if params is None:
            return None
        body = self._fetch(params)
        return SyncCursorPage(body, fetch=self._fetch, params=self._params, item_type=self._item_type)

    def iter_pages(self) -> Iterator[SyncCursorPage[T]]:
        """This page and every following page."""
        page: SyncCursorPage[T] | None = self
        while page is not None:
            yield page
            page = page.next_page()

    def __iter__(self) -> Iterator[T]:
        for page in self.iter_pages():
            yield from page.data


class AsyncCursorPage(_PageBase[T]):
    """One page; ``async for item in page`` walks every following page too."""

    def __init__(
        self, body: Any, *, fetch: AsyncFetch, params: dict[str, Any], item_type: type[Any] | None
    ) -> None:
        super().__init__(body, params, item_type)
        self._fetch = fetch

    @classmethod
    async def first(
        cls, fetch: AsyncFetch, params: dict[str, Any], item_type: type[Any] | None
    ) -> AsyncCursorPage[T]:
        """Fetch the first page with ``params``."""
        return cls(await fetch(dict(params)), fetch=fetch, params=params, item_type=item_type)

    async def next_page(self) -> AsyncCursorPage[T] | None:
        """The following page, or ``None`` on the last one."""
        params = self._next_params()
        if params is None:
            return None
        body = await self._fetch(params)
        return AsyncCursorPage(body, fetch=self._fetch, params=self._params, item_type=self._item_type)

    async def iter_pages(self) -> AsyncIterator[AsyncCursorPage[T]]:
        """This page and every following page."""
        page: AsyncCursorPage[T] | None = self
        while page is not None:
            yield page
            page = await page.next_page()

    async def __aiter__(self) -> AsyncIterator[T]:
        async for page in self.iter_pages():
            for item in page.data:
                yield item


def _call_list_next(page: CallListResponse, params: dict[str, Any]) -> dict[str, Any] | None:
    if not page.next_cursor or not page.calls:
        return None
    return {**params, "cursor": page.next_cursor}


class SyncCallList:
    """``for call in client.calls.list(...)``: every matching :class:`CallListItem`, page after page.

    ``limit`` is the page size; the filters are re-sent with each ``cursor``.
    """

    def __init__(self, fetch: SyncCallFetch, params: dict[str, Any]) -> None:
        self._fetch = fetch
        self.params = params

    def first_page(self) -> CallListResponse:
        """The first page only (it carries ``total_count``)."""
        return self._fetch(dict(self.params))

    def iter_pages(self) -> Iterator[CallListResponse]:
        """Every page in order."""
        params: dict[str, Any] | None = dict(self.params)
        while params is not None:
            page = self._fetch(params)
            yield page
            params = _call_list_next(page, self.params)

    def __iter__(self) -> Iterator[CallListItem]:
        for page in self.iter_pages():
            yield from page.calls

    def __repr__(self) -> str:
        return f"SyncCallList(params={self.params!r})"


class AsyncCallList:
    """``async for call in client.calls.list(...)``: every matching :class:`CallListItem`, page after page."""

    def __init__(self, fetch: AsyncCallFetch, params: dict[str, Any]) -> None:
        self._fetch = fetch
        self.params = params

    async def first_page(self) -> CallListResponse:
        """The first page only (it carries ``total_count``)."""
        return await self._fetch(dict(self.params))

    async def iter_pages(self) -> AsyncIterator[CallListResponse]:
        """Every page in order."""
        params: dict[str, Any] | None = dict(self.params)
        while params is not None:
            page = await self._fetch(params)
            yield page
            params = _call_list_next(page, self.params)

    async def __aiter__(self) -> AsyncIterator[CallListItem]:
        async for page in self.iter_pages():
            for call in page.calls:
                yield call

    def __repr__(self) -> str:
        return f"AsyncCallList(params={self.params!r})"
