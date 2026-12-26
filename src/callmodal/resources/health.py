"""``client.health``: liveness of the public API (specs/26 §2.2)."""

from __future__ import annotations

from callmodal._operations import operation
from callmodal.models import HealthStatus

from ._base import AsyncResource, Req, SyncResource, Timeout, model

__all__ = ["AsyncHealth", "Health"]


def _health_get() -> Req[HealthStatus]:
    return Req("GET", "/v1/health", model(HealthStatus))


class Health(SyncResource):
    """API health (blocking)."""

    @operation("health_get")
    def get(self, *, timeout: Timeout = None) -> HealthStatus:
        """Liveness of the public API: answers `{"status": "ok"}` without authentication."""
        return self._call(_health_get(), timeout=timeout)


class AsyncHealth(AsyncResource):
    """API health (asyncio)."""

    @operation("health_get")
    async def get(self, *, timeout: Timeout = None) -> HealthStatus:
        """Liveness of the public API: answers `{"status": "ok"}` without authentication."""
        return await self._call(_health_get(), timeout=timeout)
