"""``client.tools``: custom tools the agent can call (specs/26 §2.2; specs/14)."""

from __future__ import annotations

from typing import Any

from callmodal._operations import operation
from callmodal.models import ToolCreated, ToolDeleted, ToolEnvelope, ToolList, ToolTestResult

from ._base import AsyncResource, Req, SyncResource, Timeout, fields, model, path

__all__ = ["AsyncTools", "Tools"]


def _tools_list(params: dict[str, Any]) -> Req[ToolList]:
    return Req("GET", "/v1/tools", model(ToolList), params=fields(params))


def _tools_create(values: dict[str, Any]) -> Req[ToolCreated]:
    return Req("POST", "/v1/tools", model(ToolCreated), json=fields(values))


def _tools_delete(tool_id: str, params: dict[str, Any]) -> Req[ToolDeleted]:
    return Req(
        "DELETE", path("/v1/tools/{tool_id}", tool_id=tool_id), model(ToolDeleted), params=fields(params)
    )


def _tools_get(tool_id: str) -> Req[ToolEnvelope]:
    return Req("GET", path("/v1/tools/{tool_id}", tool_id=tool_id), model(ToolEnvelope))


def _tools_update(tool_id: str, values: dict[str, Any]) -> Req[ToolEnvelope]:
    return Req("POST", path("/v1/tools/{tool_id}", tool_id=tool_id), model(ToolEnvelope), json=fields(values))


def _tools_test(tool_id: str, values: dict[str, Any]) -> Req[ToolTestResult]:
    return Req(
        "POST", path("/v1/tools/{tool_id}/test", tool_id=tool_id), model(ToolTestResult), json=fields(values)
    )


class Tools(SyncResource):
    """Custom tools (blocking)."""

    @operation("tools_list")
    def list(self, *, timeout: Timeout = None, **params: Any) -> ToolList:
        """The org's live tools, newest first."""
        return self._call(_tools_list(params), timeout=timeout)

    @operation("tools_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ToolCreated:
        """Create a tool; secret header values are stored encrypted and never returned."""
        return self._call(_tools_create(body), idempotency_key, timeout)

    @operation("tools_delete")
    def delete(self, tool_id: str, *, timeout: Timeout = None, **params: Any) -> ToolDeleted:
        """Soft-delete a tool that no published resource lists (or any tool with ``force``)."""
        return self._call(_tools_delete(tool_id, params), timeout=timeout)

    @operation("tools_get")
    def get(self, tool_id: str, *, timeout: Timeout = None) -> ToolEnvelope:
        """One tool."""
        return self._call(_tools_get(tool_id), timeout=timeout)

    @operation("tools_update")
    def update(
        self, tool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ToolEnvelope:
        """Update any subset of the fields; the merged definition is validated as a whole."""
        return self._call(_tools_update(tool_id, body), idempotency_key, timeout)

    @operation("tools_test")
    def test(
        self, tool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ToolTestResult:
        """Send the tool's request once with ``input`` and ``variables``; invalid input and failed
        requests are reported in the body (``error``), not as an HTTP error.
        """
        return self._call(_tools_test(tool_id, body), idempotency_key, timeout)


class AsyncTools(AsyncResource):
    """Custom tools (asyncio)."""

    @operation("tools_list")
    async def list(self, *, timeout: Timeout = None, **params: Any) -> ToolList:
        """The org's live tools, newest first."""
        return await self._call(_tools_list(params), timeout=timeout)

    @operation("tools_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ToolCreated:
        """Create a tool; secret header values are stored encrypted and never returned."""
        return await self._call(_tools_create(body), idempotency_key, timeout)

    @operation("tools_delete")
    async def delete(self, tool_id: str, *, timeout: Timeout = None, **params: Any) -> ToolDeleted:
        """Soft-delete a tool that no published resource lists (or any tool with ``force``)."""
        return await self._call(_tools_delete(tool_id, params), timeout=timeout)

    @operation("tools_get")
    async def get(self, tool_id: str, *, timeout: Timeout = None) -> ToolEnvelope:
        """One tool."""
        return await self._call(_tools_get(tool_id), timeout=timeout)

    @operation("tools_update")
    async def update(
        self, tool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ToolEnvelope:
        """Update any subset of the fields; the merged definition is validated as a whole."""
        return await self._call(_tools_update(tool_id, body), idempotency_key, timeout)

    @operation("tools_test")
    async def test(
        self, tool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ToolTestResult:
        """Send the tool's request once with ``input`` and ``variables``; invalid input and failed
        requests are reported in the body (``error``), not as an HTTP error.
        """
        return await self._call(_tools_test(tool_id, body), idempotency_key, timeout)
