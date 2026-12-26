"""``client.memory``, ``client.contacts`` and ``client.calls.memory_changes`` (specs/26 §2.2; specs/16)."""

from __future__ import annotations

import json

import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, AsyncCursorPage, CallModal, SyncCursorPage, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])


@FLAVOURS
async def test_facts_and_open_items_bodies(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    facts = api.post("/v1/memory/mem-1/facts").respond(200, json=example("memory_facts"))
    items = api.post("/v1/memory/mem-1/open_items").respond(200, json=example("memory_open_items"))
    memory = root(flavour, client, aclient).memory

    updated = await materialize(memory.facts("mem-1", set={"diet": "vegan"}, remove=["pet"]))
    await materialize(memory.open_items("mem-1", add=["Send menu"]))

    assert isinstance(updated, models.MemoryView)
    assert json.loads(facts.calls.last.request.content) == {"set": {"diet": "vegan"}, "remove": ["pet"]}
    assert json.loads(items.calls.last.request.content) == {"add": ["Send menu"]}


@FLAVOURS
async def test_changes_page_filters_by_call(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/memory/mem-1/changes").respond(200, json=example("memory_changes"))

    page = await materialize(root(flavour, client, aclient).memory.changes("mem-1", call_id="call-9"))

    assert isinstance(page, SyncCursorPage | AsyncCursorPage)
    assert all(isinstance(item, models.MemoryChangeView) for item in page.data)
    assert dict(route.calls.last.request.url.params) == {"call_id": "call-9"}


@FLAVOURS
async def test_messages_and_call_memory_changes_are_lists(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/memory/mem-1/messages").respond(200, json=example("memory_messages"))
    api.get("/v1/calls/call-9/memory_changes").respond(200, json=example("calls_memory_changes"))
    sdk = root(flavour, client, aclient)

    messages = await materialize(sdk.memory.messages("mem-1", limit=5))
    changes = await materialize(sdk.calls.memory_changes("call-9"))

    assert isinstance(messages, list)
    assert all(isinstance(item, models.MemoryMessageView) for item in messages)
    assert isinstance(changes, list)
    assert changes
    assert all(isinstance(item, models.MemoryChangeView) for item in changes)


@FLAVOURS
async def test_contacts_update_is_a_patch(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.patch("/v1/contacts/ct-1").respond(200, json=example("contacts_update"))

    contact = await materialize(
        root(flavour, client, aclient).contacts.update("ct-1", email="ana@example.com", external_id=None)
    )

    assert isinstance(contact, models.ContactView)
    assert json.loads(route.calls.last.request.content) == {"email": "ana@example.com", "external_id": None}
