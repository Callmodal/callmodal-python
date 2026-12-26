"""``client.audit_logs``: the org's audit trail (specs/26 §2.2; specs/04)."""

from __future__ import annotations

from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import AuditLogView

from ._base import AsyncResource, PageReq, SyncResource, fields

__all__ = ["AsyncAuditLogs", "AuditLogs"]


def _audit_logs_list(params: dict[str, Any]) -> PageReq[AuditLogView]:
    return PageReq("/v1/audit_logs", AuditLogView, fields(params))


class AuditLogs(SyncResource):
    """Audit logs (blocking)."""

    @operation("audit_logs_list")
    def list(self, **params: Any) -> SyncCursorPage[AuditLogView]:
        """The org's audit entries, newest first, filtered by action, actor, resource, and time window."""
        return self._page(_audit_logs_list(params))


class AsyncAuditLogs(AsyncResource):
    """Audit logs (asyncio)."""

    @operation("audit_logs_list")
    async def list(self, **params: Any) -> AsyncCursorPage[AuditLogView]:
        """The org's audit entries, newest first, filtered by action, actor, resource, and time window."""
        return await self._page(_audit_logs_list(params))
