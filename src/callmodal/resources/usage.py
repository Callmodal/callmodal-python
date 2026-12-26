"""``client.usage``: metered usage and finished calls per day (specs/26 §2.2; specs/21)."""

from __future__ import annotations

from typing import Any

from callmodal._operations import operation
from callmodal.models import CallUsageView, CmApiRoutersUsageSchemasUsageView

from ._base import AsyncResource, Req, SyncResource, Timeout, data, fields

__all__ = ["AsyncUsage", "Usage"]


def _usage_get(params: dict[str, Any]) -> Req[CmApiRoutersUsageSchemasUsageView]:
    return Req("GET", "/v1/usage", data(CmApiRoutersUsageSchemasUsageView), params=fields(params))


def _usage_calls_get(params: dict[str, Any]) -> Req[CallUsageView]:
    return Req("GET", "/v1/usage/calls", data(CallUsageView), params=fields(params))


class Usage(SyncResource):
    """Usage (blocking)."""

    @operation("usage_get")
    def get(self, *, timeout: Timeout = None, **params: Any) -> CmApiRoutersUsageSchemasUsageView:
        """The org's metered usage (quantity and price) per UTC day and/or meter in the window."""
        return self._call(_usage_get(params), timeout=timeout)

    @operation("usage_calls_get")
    def calls_get(self, *, timeout: Timeout = None, **params: Any) -> CallUsageView:
        """The org's finished calls (count, minutes, price) per UTC day, pathway, agent, or batch."""
        return self._call(_usage_calls_get(params), timeout=timeout)


class AsyncUsage(AsyncResource):
    """Usage (asyncio)."""

    @operation("usage_get")
    async def get(self, *, timeout: Timeout = None, **params: Any) -> CmApiRoutersUsageSchemasUsageView:
        """The org's metered usage (quantity and price) per UTC day and/or meter in the window."""
        return await self._call(_usage_get(params), timeout=timeout)

    @operation("usage_calls_get")
    async def calls_get(self, *, timeout: Timeout = None, **params: Any) -> CallUsageView:
        """The org's finished calls (count, minutes, price) per UTC day, pathway, agent, or batch."""
        return await self._call(_usage_calls_get(params), timeout=timeout)
