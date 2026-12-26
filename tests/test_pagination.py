"""Cursor pagination across three pages (specs/26 §2.2, §9; specs/31 §2)."""

from __future__ import annotations

from typing import Any

import httpx
import pytest
import respx
from pydantic import BaseModel

from callmodal import AsyncCallModal, AsyncCursorPage, CallModal, SyncCursorPage

PAGES: dict[str | None, dict[str, Any]] = {
    None: {
        "data": [{"id": "a"}, {"id": "b"}],
        "errors": None,
        "pagination": {"next_cursor": "c2", "has_more": True},
    },
    "c2": {
        "data": [{"id": "c"}, {"id": "d"}],
        "errors": None,
        "pagination": {"next_cursor": "c3", "has_more": True},
    },
    "c3": {"data": [{"id": "e"}], "errors": None, "pagination": {"next_cursor": None, "has_more": False}},
}


class Item(BaseModel):
    id: str


def _serve(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json=PAGES[request.url.params.get("cursor")])


@pytest.fixture
def pages(api: respx.MockRouter) -> respx.Route:
    return api.get("/v1/agents").mock(side_effect=_serve)


def test_iteration_walks_all_pages_in_order(client: CallModal, pages: respx.Route) -> None:
    page = client.get_page("/v1/agents", params={"limit": 2, "status": "active", "folder": None})

    assert isinstance(page, SyncCursorPage)
    assert [item["id"] for item in page] == ["a", "b", "c", "d", "e"]
    assert pages.call_count == 3
    sent = [dict(call.request.url.params) for call in pages.calls]
    assert sent == [
        {"limit": "2", "status": "active"},
        {"limit": "2", "status": "active", "cursor": "c2"},
        {"limit": "2", "status": "active", "cursor": "c3"},
    ]


def test_iter_pages_and_page_fields(client: CallModal, pages: respx.Route) -> None:
    page = client.get_page("/v1/agents", item_type=Item)

    assert page.data == [Item(id="a"), Item(id="b")]
    assert page.has_more is True
    assert page.next_cursor == "c2"
    assert repr(page) == "SyncCursorPage(items=2, has_more=True, next_cursor='c2')"
    all_pages = list(page.iter_pages())
    assert len(all_pages) == 3
    assert all_pages[-1].has_more is False
    assert all_pages[-1].next_page() is None


def test_has_more_without_cursor_stops(client: CallModal, api: respx.MockRouter) -> None:
    api.get("/v1/odd").mock(
        return_value=httpx.Response(
            200, json={"data": [1], "pagination": {"has_more": True, "next_cursor": ""}}
        )
    )

    page = client.get_page("/v1/odd")

    assert list(page) == [1]
    assert page.has_more is False


@pytest.mark.parametrize("body", [{"data": None}, {"status": "success"}, {"data": [1], "pagination": "x"}])
def test_malformed_bodies_end_iteration(
    body: dict[str, Any], client: CallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/odd").mock(return_value=httpx.Response(200, json=body))

    page = client.get_page("/v1/odd")

    assert page.has_more is False
    assert page.next_cursor is None


async def test_async_iteration_walks_all_pages(aclient: AsyncCallModal, pages: respx.Route) -> None:
    page = await aclient.get_page("/v1/agents", item_type=Item, params={"limit": 2})

    assert isinstance(page, AsyncCursorPage)
    assert [item.id async for item in page] == ["a", "b", "c", "d", "e"]
    assert pages.call_count == 3
    assert pages.calls.last.request.url.params["limit"] == "2"


async def test_async_iter_pages(aclient: AsyncCallModal, pages: respx.Route) -> None:
    page = await aclient.get_page("/v1/agents")

    counted = [len(p.data) async for p in page.iter_pages()]

    assert counted == [2, 2, 1]
