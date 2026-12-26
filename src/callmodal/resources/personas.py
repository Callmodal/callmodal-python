"""``client.personas``: versioned personas (specs/26 §2.2; specs/12)."""

from __future__ import annotations

import builtins
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import PersonaDeleted, PersonaDetail, PersonaVersionView, PersonaView

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, data_list, fields, path

__all__ = ["AsyncPersonas", "Personas"]


def _personas_list(params: dict[str, Any]) -> PageReq[PersonaView]:
    return PageReq("/v1/personas", PersonaView, fields(params))


def _personas_create(values: dict[str, Any]) -> Req[PersonaDetail]:
    return Req("POST", "/v1/personas", data(PersonaDetail), json=fields(values))


def _personas_legacy_create(values: dict[str, Any]) -> Req[PersonaDetail]:
    return Req("POST", "/v1/personas/legacy", data(PersonaDetail), json=fields(values))


def _personas_delete(persona_id: str, params: dict[str, Any]) -> Req[PersonaDeleted]:
    return Req(
        "DELETE",
        path("/v1/personas/{persona_id}", persona_id=persona_id),
        data(PersonaDeleted),
        params=fields(params),
    )


def _personas_get(persona_id: str, params: dict[str, Any]) -> Req[PersonaDetail]:
    return Req(
        "GET",
        path("/v1/personas/{persona_id}", persona_id=persona_id),
        data(PersonaDetail),
        params=fields(params),
    )


def _personas_update(persona_id: str, values: dict[str, Any]) -> Req[PersonaDetail]:
    return Req(
        "PATCH",
        path("/v1/personas/{persona_id}", persona_id=persona_id),
        data(PersonaDetail),
        json=fields(values),
    )


def _personas_publish(persona_id: str, values: dict[str, Any]) -> Req[PersonaDetail]:
    return Req(
        "POST",
        path("/v1/personas/{persona_id}/publish", persona_id=persona_id),
        data(PersonaDetail),
        json=fields(values),
    )


def _personas_revert(persona_id: str, values: dict[str, Any]) -> Req[PersonaDetail]:
    return Req(
        "POST",
        path("/v1/personas/{persona_id}/revert", persona_id=persona_id),
        data(PersonaDetail),
        json=fields(values),
    )


def _personas_versions(persona_id: str) -> Req[builtins.list[PersonaVersionView]]:
    return Req(
        "GET",
        path("/v1/personas/{persona_id}/versions", persona_id=persona_id),
        data_list(PersonaVersionView),
    )


class Personas(SyncResource):
    """Personas (blocking)."""

    @operation("personas_list")
    def list(self, **params: Any) -> SyncCursorPage[PersonaView]:
        """The org's personas, newest first."""
        return self._page(_personas_list(params))

    @operation("personas_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Create a persona with its draft version 1 (config problems are `config.` fields)."""
        return self._call(_personas_create(body), idempotency_key, timeout)

    @operation("personas_legacy_create")
    def legacy_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Create a legacy preset (`legacy: true`, version 1 published); Send Call request fields win
        over it.
        """
        return self._call(_personas_legacy_create(body), idempotency_key, timeout)

    @operation("personas_delete")
    def delete(self, persona_id: str, *, timeout: Timeout = None, **params: Any) -> PersonaDeleted:
        """Soft-delete a persona no live widget or number runs (`409 CONFLICT` with `details.references`)."""
        return self._call(_personas_delete(persona_id, params), timeout=timeout)

    @operation("personas_get")
    def get(self, persona_id: str, *, timeout: Timeout = None, **params: Any) -> PersonaDetail:
        """One persona with the config of the selected version."""
        return self._call(_personas_get(persona_id, params), timeout=timeout)

    @operation("personas_update")
    def update(self, persona_id: str, *, timeout: Timeout = None, **body: Any) -> PersonaDetail:
        """Edit the persona and its draft; a sent `config` replaces the draft config whole."""
        return self._call(_personas_update(persona_id, body), timeout=timeout)

    @operation("personas_publish")
    def publish(
        self, persona_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Make a version (default: the draft) the production version; publishing the draft opens a new
        draft.
        """
        return self._call(_personas_publish(persona_id, body), idempotency_key, timeout)

    @operation("personas_revert")
    def revert(
        self, persona_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Replace the draft config with a copy of a version's config."""
        return self._call(_personas_revert(persona_id, body), idempotency_key, timeout)

    @operation("personas_versions")
    def versions(self, persona_id: str, *, timeout: Timeout = None) -> builtins.list[PersonaVersionView]:
        """Every version of the persona, newest first."""
        return self._call(_personas_versions(persona_id), timeout=timeout)


class AsyncPersonas(AsyncResource):
    """Personas (asyncio)."""

    @operation("personas_list")
    async def list(self, **params: Any) -> AsyncCursorPage[PersonaView]:
        """The org's personas, newest first."""
        return await self._page(_personas_list(params))

    @operation("personas_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Create a persona with its draft version 1 (config problems are `config.` fields)."""
        return await self._call(_personas_create(body), idempotency_key, timeout)

    @operation("personas_legacy_create")
    async def legacy_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Create a legacy preset (`legacy: true`, version 1 published); Send Call request fields win
        over it.
        """
        return await self._call(_personas_legacy_create(body), idempotency_key, timeout)

    @operation("personas_delete")
    async def delete(self, persona_id: str, *, timeout: Timeout = None, **params: Any) -> PersonaDeleted:
        """Soft-delete a persona no live widget or number runs (`409 CONFLICT` with `details.references`)."""
        return await self._call(_personas_delete(persona_id, params), timeout=timeout)

    @operation("personas_get")
    async def get(self, persona_id: str, *, timeout: Timeout = None, **params: Any) -> PersonaDetail:
        """One persona with the config of the selected version."""
        return await self._call(_personas_get(persona_id, params), timeout=timeout)

    @operation("personas_update")
    async def update(self, persona_id: str, *, timeout: Timeout = None, **body: Any) -> PersonaDetail:
        """Edit the persona and its draft; a sent `config` replaces the draft config whole."""
        return await self._call(_personas_update(persona_id, body), timeout=timeout)

    @operation("personas_publish")
    async def publish(
        self, persona_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Make a version (default: the draft) the production version; publishing the draft opens a new
        draft.
        """
        return await self._call(_personas_publish(persona_id, body), idempotency_key, timeout)

    @operation("personas_revert")
    async def revert(
        self, persona_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PersonaDetail:
        """Replace the draft config with a copy of a version's config."""
        return await self._call(_personas_revert(persona_id, body), idempotency_key, timeout)

    @operation("personas_versions")
    async def versions(
        self, persona_id: str, *, timeout: Timeout = None
    ) -> builtins.list[PersonaVersionView]:
        """Every version of the persona, newest first."""
        return await self._call(_personas_versions(persona_id), timeout=timeout)
