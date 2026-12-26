"""``client.memory`` and ``client.contacts``: cross-channel memory and contacts (specs/26 §2.2; specs/20)."""

from __future__ import annotations

import builtins
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    ContactDeleted,
    ContactView,
    ErasureStarted,
    ErasureView,
    MemoryChangeView,
    MemoryContext,
    MemoryDeleted,
    MemoryMessageView,
    MemoryView,
)

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, data_list, fields, path

__all__ = ["AsyncContacts", "AsyncMemory", "Contacts", "Memory"]


def _memory_list(params: dict[str, Any]) -> PageReq[MemoryView]:
    return PageReq("/v1/memory", MemoryView, fields(params))


def _memory_create(values: dict[str, Any]) -> Req[MemoryView]:
    return Req("POST", "/v1/memory", data(MemoryView), json=fields(values))


def _memory_get(memory_id: str) -> Req[MemoryView]:
    return Req("GET", path("/v1/memory/{memory_id}", memory_id=memory_id), data(MemoryView))


def _memory_delete(memory_id: str) -> Req[MemoryDeleted]:
    return Req("DELETE", path("/v1/memory/{memory_id}", memory_id=memory_id), data(MemoryDeleted))


def _memory_add_call(memory_id: str, values: dict[str, Any]) -> Req[MemoryView]:
    return Req(
        "POST",
        path("/v1/memory/{memory_id}/add-call", memory_id=memory_id),
        data(MemoryView),
        json=fields(values),
    )


def _memory_changes(memory_id: str, params: dict[str, Any]) -> PageReq[MemoryChangeView]:
    return PageReq(
        path("/v1/memory/{memory_id}/changes", memory_id=memory_id), MemoryChangeView, fields(params)
    )


def _memory_context(memory_id: str) -> Req[MemoryContext]:
    return Req("GET", path("/v1/memory/{memory_id}/context", memory_id=memory_id), data(MemoryContext))


def _memory_disable(memory_id: str) -> Req[MemoryView]:
    return Req("POST", path("/v1/memory/{memory_id}/disable", memory_id=memory_id), data(MemoryView))


def _memory_enable(memory_id: str) -> Req[MemoryView]:
    return Req("POST", path("/v1/memory/{memory_id}/enable", memory_id=memory_id), data(MemoryView))


def _memory_facts(memory_id: str, values: dict[str, Any]) -> Req[MemoryView]:
    return Req(
        "POST",
        path("/v1/memory/{memory_id}/facts", memory_id=memory_id),
        data(MemoryView),
        json=fields(values),
    )


def _memory_messages(memory_id: str, params: dict[str, Any]) -> Req[builtins.list[MemoryMessageView]]:
    return Req(
        "GET",
        path("/v1/memory/{memory_id}/messages", memory_id=memory_id),
        data_list(MemoryMessageView),
        params=fields(params),
    )


def _memory_open_items(memory_id: str, values: dict[str, Any]) -> Req[MemoryView]:
    return Req(
        "POST",
        path("/v1/memory/{memory_id}/open_items", memory_id=memory_id),
        data(MemoryView),
        json=fields(values),
    )


def _memory_reset(memory_id: str) -> Req[MemoryView]:
    return Req("POST", path("/v1/memory/{memory_id}/reset", memory_id=memory_id), data(MemoryView))


def _memory_summary(memory_id: str, values: dict[str, Any]) -> Req[MemoryView]:
    return Req(
        "POST",
        path("/v1/memory/{memory_id}/summary", memory_id=memory_id),
        data(MemoryView),
        json=fields(values),
    )


def _contacts_list(params: dict[str, Any]) -> PageReq[ContactView]:
    return PageReq("/v1/contacts", ContactView, fields(params))


def _contacts_create(values: dict[str, Any]) -> Req[ContactView]:
    return Req("POST", "/v1/contacts", data(ContactView), json=fields(values))


def _contacts_get(contact_id: str) -> Req[ContactView]:
    return Req("GET", path("/v1/contacts/{contact_id}", contact_id=contact_id), data(ContactView))


def _contacts_update(contact_id: str, values: dict[str, Any]) -> Req[ContactView]:
    return Req(
        "PATCH",
        path("/v1/contacts/{contact_id}", contact_id=contact_id),
        data(ContactView),
        json=fields(values),
    )


def _contacts_delete(contact_id: str) -> Req[ContactDeleted]:
    return Req("DELETE", path("/v1/contacts/{contact_id}", contact_id=contact_id), data(ContactDeleted))


def _contacts_erase(values: dict[str, Any]) -> Req[ErasureStarted]:
    return Req("POST", "/v1/contacts/erase", data(ErasureStarted), json=fields(values))


def _contacts_erase_get(erasure_id: str) -> Req[ErasureView]:
    return Req("GET", path("/v1/contacts/erase/{erasure_id}", erasure_id=erasure_id), data(ErasureView))


class Memory(SyncResource):
    """Memories (blocking)."""

    @operation("memory_list")
    def list(self, **params: Any) -> SyncCursorPage[MemoryView]:
        """The org's memories whose contact matches every given identifier, newest first."""
        return self._page(_memory_list(params))

    @operation("memory_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """The memory of the contact found by `external_id`, phone, then email (created with the memory
        when new) in the persona scope. `400 INVALID_INPUT` without an identifier; `404 NOT_FOUND` for an
        unknown persona.
        """
        return self._call(_memory_create(body), idempotency_key, timeout)

    @operation("memory_get")
    def get(self, memory_id: str, *, timeout: Timeout = None) -> MemoryView:
        """One memory."""
        return self._call(_memory_get(memory_id), timeout=timeout)

    @operation("memory_delete")
    def delete(self, memory_id: str, *, timeout: Timeout = None) -> MemoryDeleted:
        """Delete the memory and its changes (the contact stays)."""
        return self._call(_memory_delete(memory_id), timeout=timeout)

    @operation("memory_add_call")
    def add_call(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Legacy: update the memory from an ended call's transcript and answer the result (waits up to 30
        s: `504 UPSTREAM_TIMEOUT` past it, `503 SERVICE_UNAVAILABLE` when the update cannot run).
        """
        return self._call(_memory_add_call(memory_id, body), idempotency_key, timeout)

    @operation("memory_changes")
    def changes(self, memory_id: str, **params: Any) -> SyncCursorPage[MemoryChangeView]:
        """The memory's changes, newest first."""
        return self._page(_memory_changes(memory_id, params))

    @operation("memory_context")
    def context(self, memory_id: str, *, timeout: Timeout = None) -> MemoryContext:
        """The prompt block a call would get (specs/20 §2.4), dates in the org's timezone."""
        return self._call(_memory_context(memory_id), timeout=timeout)

    @operation("memory_disable")
    def disable(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> MemoryView:
        """Stop calls from injecting or updating the memory (the API can still edit it)."""
        return self._call(_memory_disable(memory_id), idempotency_key, timeout)

    @operation("memory_enable")
    def enable(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> MemoryView:
        """Let calls inject and update the memory again."""
        return self._call(_memory_enable(memory_id), idempotency_key, timeout)

    @operation("memory_facts")
    def facts(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Delete, then set facts (a key in both is set)."""
        return self._call(_memory_facts(memory_id, body), idempotency_key, timeout)

    @operation("memory_messages")
    def messages(
        self, memory_id: str, *, timeout: Timeout = None, **params: Any
    ) -> builtins.list[MemoryMessageView]:
        """The last `limit` messages across channels, oldest first."""
        return self._call(_memory_messages(memory_id, params), timeout=timeout)

    @operation("memory_open_items")
    def open_items(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Close open items by id and add new ones; unknown or closed ids are ignored."""
        return self._call(_memory_open_items(memory_id, body), idempotency_key, timeout)

    @operation("memory_reset")
    def reset(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> MemoryView:
        """Clear summary, facts, open items, and recent messages (a `reset` change row records what was
        there).
        """
        return self._call(_memory_reset(memory_id), idempotency_key, timeout)

    @operation("memory_summary")
    def summary(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Replace the summary (cut to 120 words, card numbers masked)."""
        return self._call(_memory_summary(memory_id, body), idempotency_key, timeout)


class AsyncMemory(AsyncResource):
    """Memories (asyncio)."""

    @operation("memory_list")
    async def list(self, **params: Any) -> AsyncCursorPage[MemoryView]:
        """The org's memories whose contact matches every given identifier, newest first."""
        return await self._page(_memory_list(params))

    @operation("memory_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """The memory of the contact found by `external_id`, phone, then email (created with the memory
        when new) in the persona scope. `400 INVALID_INPUT` without an identifier; `404 NOT_FOUND` for an
        unknown persona.
        """
        return await self._call(_memory_create(body), idempotency_key, timeout)

    @operation("memory_get")
    async def get(self, memory_id: str, *, timeout: Timeout = None) -> MemoryView:
        """One memory."""
        return await self._call(_memory_get(memory_id), timeout=timeout)

    @operation("memory_delete")
    async def delete(self, memory_id: str, *, timeout: Timeout = None) -> MemoryDeleted:
        """Delete the memory and its changes (the contact stays)."""
        return await self._call(_memory_delete(memory_id), timeout=timeout)

    @operation("memory_add_call")
    async def add_call(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Legacy: update the memory from an ended call's transcript and answer the result (waits up to 30
        s: `504 UPSTREAM_TIMEOUT` past it, `503 SERVICE_UNAVAILABLE` when the update cannot run).
        """
        return await self._call(_memory_add_call(memory_id, body), idempotency_key, timeout)

    @operation("memory_changes")
    async def changes(self, memory_id: str, **params: Any) -> AsyncCursorPage[MemoryChangeView]:
        """The memory's changes, newest first."""
        return await self._page(_memory_changes(memory_id, params))

    @operation("memory_context")
    async def context(self, memory_id: str, *, timeout: Timeout = None) -> MemoryContext:
        """The prompt block a call would get (specs/20 §2.4), dates in the org's timezone."""
        return await self._call(_memory_context(memory_id), timeout=timeout)

    @operation("memory_disable")
    async def disable(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> MemoryView:
        """Stop calls from injecting or updating the memory (the API can still edit it)."""
        return await self._call(_memory_disable(memory_id), idempotency_key, timeout)

    @operation("memory_enable")
    async def enable(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> MemoryView:
        """Let calls inject and update the memory again."""
        return await self._call(_memory_enable(memory_id), idempotency_key, timeout)

    @operation("memory_facts")
    async def facts(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Delete, then set facts (a key in both is set)."""
        return await self._call(_memory_facts(memory_id, body), idempotency_key, timeout)

    @operation("memory_messages")
    async def messages(
        self, memory_id: str, *, timeout: Timeout = None, **params: Any
    ) -> builtins.list[MemoryMessageView]:
        """The last `limit` messages across channels, oldest first."""
        return await self._call(_memory_messages(memory_id, params), timeout=timeout)

    @operation("memory_open_items")
    async def open_items(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Close open items by id and add new ones; unknown or closed ids are ignored."""
        return await self._call(_memory_open_items(memory_id, body), idempotency_key, timeout)

    @operation("memory_reset")
    async def reset(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> MemoryView:
        """Clear summary, facts, open items, and recent messages (a `reset` change row records what was
        there).
        """
        return await self._call(_memory_reset(memory_id), idempotency_key, timeout)

    @operation("memory_summary")
    async def summary(
        self, memory_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemoryView:
        """Replace the summary (cut to 120 words, card numbers masked)."""
        return await self._call(_memory_summary(memory_id, body), idempotency_key, timeout)


class Contacts(SyncResource):
    """Contacts (blocking)."""

    @operation("contacts_list")
    def list(self, **params: Any) -> SyncCursorPage[ContactView]:
        """The org's contacts matching every given identifier, newest first."""
        return self._page(_contacts_list(params))

    @operation("contacts_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ContactView:
        """Create a contact with at least one identifier (`400 INVALID_INPUT` otherwise); an identifier
        another contact holds is `409 CONFLICT` (`details.field`).
        """
        return self._call(_contacts_create(body), idempotency_key, timeout)

    @operation("contacts_get")
    def get(self, contact_id: str, *, timeout: Timeout = None) -> ContactView:
        """One contact."""
        return self._call(_contacts_get(contact_id), timeout=timeout)

    @operation("contacts_update")
    def update(
        self, contact_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ContactView:
        """Change the sent fields; `null` clears an identifier (one must remain) or the name."""
        return self._call(_contacts_update(contact_id, body), idempotency_key, timeout)

    @operation("contacts_delete")
    def delete(self, contact_id: str, *, timeout: Timeout = None) -> ContactDeleted:
        """Delete the contact with its memories and their changes."""
        return self._call(_contacts_delete(contact_id), timeout=timeout)

    @operation("contacts_erase")
    def erase(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ErasureStarted:
        """Erase everyone matching any given identifier (right to erasure); follow it with
        :meth:`get_erasure`.
        """
        return self._call(_contacts_erase(body), idempotency_key, timeout)

    @operation("contacts_erase_get")
    def get_erasure(self, erasure_id: str, *, timeout: Timeout = None) -> ErasureView:
        """The erasure's status and, once completed, its counts."""
        return self._call(_contacts_erase_get(erasure_id), timeout=timeout)


class AsyncContacts(AsyncResource):
    """Contacts (asyncio)."""

    @operation("contacts_list")
    async def list(self, **params: Any) -> AsyncCursorPage[ContactView]:
        """The org's contacts matching every given identifier, newest first."""
        return await self._page(_contacts_list(params))

    @operation("contacts_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ContactView:
        """Create a contact with at least one identifier (`400 INVALID_INPUT` otherwise); an identifier
        another contact holds is `409 CONFLICT` (`details.field`).
        """
        return await self._call(_contacts_create(body), idempotency_key, timeout)

    @operation("contacts_get")
    async def get(self, contact_id: str, *, timeout: Timeout = None) -> ContactView:
        """One contact."""
        return await self._call(_contacts_get(contact_id), timeout=timeout)

    @operation("contacts_update")
    async def update(
        self, contact_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ContactView:
        """Change the sent fields; `null` clears an identifier (one must remain) or the name."""
        return await self._call(_contacts_update(contact_id, body), idempotency_key, timeout)

    @operation("contacts_delete")
    async def delete(self, contact_id: str, *, timeout: Timeout = None) -> ContactDeleted:
        """Delete the contact with its memories and their changes."""
        return await self._call(_contacts_delete(contact_id), timeout=timeout)

    @operation("contacts_erase")
    async def erase(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ErasureStarted:
        """Erase everyone matching any given identifier (right to erasure); follow it with
        :meth:`get_erasure`.
        """
        return await self._call(_contacts_erase(body), idempotency_key, timeout)

    @operation("contacts_erase_get")
    async def get_erasure(self, erasure_id: str, *, timeout: Timeout = None) -> ErasureView:
        """The erasure's status and, once completed, its counts."""
        return await self._call(_contacts_erase_get(erasure_id), timeout=timeout)
