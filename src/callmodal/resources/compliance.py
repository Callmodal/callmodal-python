"""``client.compliance``: the org's do-not-call list (specs/26 §2.2; specs/23)."""

from __future__ import annotations

from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import DncCheckResponse, DncEntryDeleted, DncEntryView, DncImportStarted, DncImportView

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, fields, path, text
from ._files import FileInputs, file_parts

__all__ = ["AsyncCompliance", "AsyncComplianceDnc", "Compliance", "ComplianceDnc"]


def _dnc_list(params: dict[str, Any]) -> PageReq[DncEntryView]:
    return PageReq("/v1/dnc", DncEntryView, fields(params))


def _dnc_create(values: dict[str, Any]) -> Req[DncEntryView]:
    return Req("POST", "/v1/dnc", data(DncEntryView), json=fields(values))


def _dnc_check(values: dict[str, Any]) -> Req[DncCheckResponse]:
    return Req("POST", "/v1/dnc/check", data(DncCheckResponse), json=fields(values))


def _dnc_export() -> Req[str]:
    return Req("GET", "/v1/dnc/export", text)


def _dnc_import_get(import_id: str) -> Req[DncImportView]:
    return Req("GET", path("/v1/dnc/imports/{import_id}", import_id=import_id), data(DncImportView))


def _dnc_delete(phone_number: str) -> Req[DncEntryDeleted]:
    return Req("DELETE", path("/v1/dnc/{phone_number}", phone_number=phone_number), data(DncEntryDeleted))


def _dnc_import(file: FileInputs) -> Req[DncImportStarted]:
    return Req(
        "POST",
        "/v1/dnc/import",
        data(DncImportStarted),
        files=file_parts("file", file, default_name="dnc.csv"),
    )


class ComplianceDnc(SyncResource):
    """Do-not-call list (blocking)."""

    @operation("dnc_list")
    def list(self, **params: Any) -> SyncCursorPage[DncEntryView]:
        """The org's own entries, newest first (expired ones included; never the platform's or a
        parent's).
        """
        return self._page(_dnc_list(params))

    @operation("dnc_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DncEntryView:
        """Put a number on the org's list (source `api`, or `manual` from the dashboard). ``409 CONFLICT``
        with ``details.id`` while the number is listed and unexpired; an expired entry is renewed in
        place.
        """
        return self._call(_dnc_create(body), idempotency_key, timeout)

    @operation("dnc_check")
    def check(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DncCheckResponse:
        """Whether each number is blocked for the org (own list, platform blacklist, or a shared parent
        list), in request order; nothing is changed.
        """
        return self._call(_dnc_check(body), idempotency_key, timeout)

    @operation("dnc_export")
    def export(self, *, timeout: Timeout = None) -> str:
        """The org's entries as a CSV download (the columns `POST /v1/dnc/import` reads first)."""
        return self._call(_dnc_export(), timeout=timeout)

    @operation("dnc_import_get")
    def import_get(self, import_id: str, *, timeout: Timeout = None) -> DncImportView:
        """An import's status and counters (`total` rows read, `inserted`, `invalid`, `duplicates`)."""
        return self._call(_dnc_import_get(import_id), timeout=timeout)

    @operation("dnc_delete")
    def delete(self, phone_number: str, *, timeout: Timeout = None) -> DncEntryDeleted:
        """Remove the org's entry for the number; ``404 NOT_FOUND`` when the org has none. Opt-out entries
        need the owner or admin role from the dashboard (API keys with `compliance:write` may remove
        them).
        """
        return self._call(_dnc_delete(phone_number), timeout=timeout)

    @operation("dnc_import")
    def import_(
        self, file: FileInputs, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> DncImportStarted:
        """Import a CSV (multipart ``file``: header ``phone_number``, optional ``reason`` and ``expires_at``;
        at most 100 MiB and 1 000 000 rows) into the org's list in the background; poll ``import_get``.
        """
        return self._call(_dnc_import(file), idempotency_key, timeout)


class AsyncComplianceDnc(AsyncResource):
    """Do-not-call list (asyncio)."""

    @operation("dnc_list")
    async def list(self, **params: Any) -> AsyncCursorPage[DncEntryView]:
        """The org's own entries, newest first (expired ones included; never the platform's or a
        parent's).
        """
        return await self._page(_dnc_list(params))

    @operation("dnc_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DncEntryView:
        """Put a number on the org's list (source `api`, or `manual` from the dashboard). ``409 CONFLICT``
        with ``details.id`` while the number is listed and unexpired; an expired entry is renewed in
        place.
        """
        return await self._call(_dnc_create(body), idempotency_key, timeout)

    @operation("dnc_check")
    async def check(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DncCheckResponse:
        """Whether each number is blocked for the org (own list, platform blacklist, or a shared parent
        list), in request order; nothing is changed.
        """
        return await self._call(_dnc_check(body), idempotency_key, timeout)

    @operation("dnc_export")
    async def export(self, *, timeout: Timeout = None) -> str:
        """The org's entries as a CSV download (the columns `POST /v1/dnc/import` reads first)."""
        return await self._call(_dnc_export(), timeout=timeout)

    @operation("dnc_import_get")
    async def import_get(self, import_id: str, *, timeout: Timeout = None) -> DncImportView:
        """An import's status and counters (`total` rows read, `inserted`, `invalid`, `duplicates`)."""
        return await self._call(_dnc_import_get(import_id), timeout=timeout)

    @operation("dnc_delete")
    async def delete(self, phone_number: str, *, timeout: Timeout = None) -> DncEntryDeleted:
        """Remove the org's entry for the number; ``404 NOT_FOUND`` when the org has none. Opt-out entries
        need the owner or admin role from the dashboard (API keys with `compliance:write` may remove
        them).
        """
        return await self._call(_dnc_delete(phone_number), timeout=timeout)

    @operation("dnc_import")
    async def import_(
        self, file: FileInputs, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> DncImportStarted:
        """Import a CSV (multipart ``file``: header ``phone_number``, optional ``reason`` and ``expires_at``;
        at most 100 MiB and 1 000 000 rows) into the org's list in the background; poll ``import_get``.
        """
        return await self._call(_dnc_import(file), idempotency_key, timeout)


class Compliance(SyncResource):
    """Compliance (blocking)."""

    @cached_property
    def dnc(self) -> ComplianceDnc:
        """The org's do-not-call list."""
        return ComplianceDnc(self._client)


class AsyncCompliance(AsyncResource):
    """Compliance (asyncio)."""

    @cached_property
    def dnc(self) -> AsyncComplianceDnc:
        """The org's do-not-call list."""
        return AsyncComplianceDnc(self._client)
