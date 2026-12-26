"""``client.agents``: agents, their versions and experiments (specs/26 §2.2; specs/12)."""

from __future__ import annotations

import builtins
from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    AgentDeleted,
    AgentResolved,
    AgentVersionView,
    AgentView,
    ExperimentResults,
    ExperimentView,
)

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, data_list, fields, path

__all__ = [
    "AgentExperiments",
    "AgentVersions",
    "Agents",
    "AsyncAgentExperiments",
    "AsyncAgentVersions",
    "AsyncAgents",
]


def _agents_versions(agent_id: str, params: dict[str, Any]) -> Req[builtins.list[AgentVersionView]]:
    return Req(
        "GET",
        path("/v1/agents/{agent_id}/versions", agent_id=agent_id),
        data_list(AgentVersionView),
        params=fields(params),
    )


def _agents_version_create(agent_id: str, values: dict[str, Any]) -> Req[AgentVersionView]:
    return Req(
        "POST",
        path("/v1/agents/{agent_id}/versions", agent_id=agent_id),
        data(AgentVersionView),
        json=fields(values),
    )


def _agents_version_get(agent_id: str, semver: str) -> Req[AgentVersionView]:
    return Req(
        "GET",
        path("/v1/agents/{agent_id}/versions/{semver}", agent_id=agent_id, semver=semver),
        data(AgentVersionView),
    )


def _experiments_list(params: dict[str, Any]) -> PageReq[ExperimentView]:
    return PageReq("/v1/experiments", ExperimentView, fields(params))


def _experiments_create(values: dict[str, Any]) -> Req[ExperimentView]:
    return Req("POST", "/v1/experiments", data(ExperimentView), json=fields(values))


def _experiments_get(experiment_id: str) -> Req[ExperimentView]:
    return Req(
        "GET", path("/v1/experiments/{experiment_id}", experiment_id=experiment_id), data(ExperimentView)
    )


def _experiments_promote(experiment_id: str, values: dict[str, Any]) -> Req[ExperimentView]:
    return Req(
        "POST",
        path("/v1/experiments/{experiment_id}/promote", experiment_id=experiment_id),
        data(ExperimentView),
        json=fields(values),
    )


def _experiments_results(experiment_id: str) -> Req[ExperimentResults]:
    return Req(
        "GET",
        path("/v1/experiments/{experiment_id}/results", experiment_id=experiment_id),
        data(ExperimentResults),
    )


def _experiments_start(experiment_id: str) -> Req[ExperimentView]:
    return Req(
        "POST",
        path("/v1/experiments/{experiment_id}/start", experiment_id=experiment_id),
        data(ExperimentView),
    )


def _experiments_stop(experiment_id: str) -> Req[ExperimentView]:
    return Req(
        "POST",
        path("/v1/experiments/{experiment_id}/stop", experiment_id=experiment_id),
        data(ExperimentView),
    )


def _agents_list(params: dict[str, Any]) -> PageReq[AgentView]:
    return PageReq("/v1/agents", AgentView, fields(params))


def _agents_create(values: dict[str, Any]) -> Req[AgentView]:
    return Req("POST", "/v1/agents", data(AgentView), json=fields(values))


def _agents_delete(agent_id: str, params: dict[str, Any]) -> Req[AgentDeleted]:
    return Req(
        "DELETE", path("/v1/agents/{agent_id}", agent_id=agent_id), data(AgentDeleted), params=fields(params)
    )


def _agents_get(agent_id: str) -> Req[AgentView]:
    return Req("GET", path("/v1/agents/{agent_id}", agent_id=agent_id), data(AgentView))


def _agents_update(agent_id: str, values: dict[str, Any]) -> Req[AgentView]:
    return Req(
        "PATCH", path("/v1/agents/{agent_id}", agent_id=agent_id), data(AgentView), json=fields(values)
    )


def _agents_pins(agent_id: str, values: dict[str, Any]) -> Req[AgentView]:
    return Req(
        "PUT", path("/v1/agents/{agent_id}/pins", agent_id=agent_id), data(AgentView), json=fields(values)
    )


def _agents_resolve(agent_id: str, values: dict[str, Any]) -> Req[AgentResolved]:
    return Req(
        "POST",
        path("/v1/agents/{agent_id}/resolve", agent_id=agent_id),
        data(AgentResolved),
        json=fields(values),
    )


class AgentVersions(SyncResource):
    """Agent versions (blocking)."""

    @operation("agents_versions")
    def list(
        self, agent_id: str, *, timeout: Timeout = None, **params: Any
    ) -> builtins.list[AgentVersionView]:
        """The agent's versions, newest first."""
        return self._call(_agents_versions(agent_id, params), timeout=timeout)

    @operation("agents_version_create")
    def create(
        self, agent_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentVersionView:
        """Create an immutable version; `semver` must be greater than every semver on its branch."""
        return self._call(_agents_version_create(agent_id, body), idempotency_key, timeout)

    @operation("agents_version_get")
    def get(self, agent_id: str, semver: str, *, timeout: Timeout = None) -> AgentVersionView:
        """One version of the agent."""
        return self._call(_agents_version_get(agent_id, semver), timeout=timeout)


class AsyncAgentVersions(AsyncResource):
    """Agent versions (asyncio)."""

    @operation("agents_versions")
    async def list(
        self, agent_id: str, *, timeout: Timeout = None, **params: Any
    ) -> builtins.list[AgentVersionView]:
        """The agent's versions, newest first."""
        return await self._call(_agents_versions(agent_id, params), timeout=timeout)

    @operation("agents_version_create")
    async def create(
        self, agent_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentVersionView:
        """Create an immutable version; `semver` must be greater than every semver on its branch."""
        return await self._call(_agents_version_create(agent_id, body), idempotency_key, timeout)

    @operation("agents_version_get")
    async def get(self, agent_id: str, semver: str, *, timeout: Timeout = None) -> AgentVersionView:
        """One version of the agent."""
        return await self._call(_agents_version_get(agent_id, semver), timeout=timeout)


class AgentExperiments(SyncResource):
    """A/B experiments between agent versions (blocking)."""

    @operation("experiments_list")
    def list(self, **params: Any) -> SyncCursorPage[ExperimentView]:
        """The org's experiments, newest first."""
        return self._page(_experiments_list(params))

    @operation("experiments_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ExperimentView:
        """Create a `draft` experiment over versions of one agent (plan feature `experiments`)."""
        return self._call(_experiments_create(body), idempotency_key, timeout)

    @operation("experiments_get")
    def get(self, experiment_id: str, *, timeout: Timeout = None) -> ExperimentView:
        """One experiment with its arms."""
        return self._call(_experiments_get(experiment_id), timeout=timeout)

    @operation("experiments_promote")
    def promote(
        self, experiment_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ExperimentView:
        """Pin the arm's version to `production` and stop the experiment."""
        return self._call(_experiments_promote(experiment_id, body), idempotency_key, timeout)

    @operation("experiments_results")
    def results(self, experiment_id: str, *, timeout: Timeout = None) -> ExperimentResults:
        """Per arm: completed calls, every metric with its 95 % interval, and the test against arm 0."""
        return self._call(_experiments_results(experiment_id), timeout=timeout)

    @operation("experiments_start")
    def start(
        self, experiment_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> ExperimentView:
        """Start a `draft` experiment; an agent runs at most one experiment at a time (`409 CONFLICT`)."""
        return self._call(_experiments_start(experiment_id), idempotency_key, timeout)

    @operation("experiments_stop")
    def stop(
        self, experiment_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> ExperimentView:
        """Stop a running experiment; calls go back to the agent's pinned version."""
        return self._call(_experiments_stop(experiment_id), idempotency_key, timeout)


class AsyncAgentExperiments(AsyncResource):
    """A/B experiments between agent versions (asyncio)."""

    @operation("experiments_list")
    async def list(self, **params: Any) -> AsyncCursorPage[ExperimentView]:
        """The org's experiments, newest first."""
        return await self._page(_experiments_list(params))

    @operation("experiments_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ExperimentView:
        """Create a `draft` experiment over versions of one agent (plan feature `experiments`)."""
        return await self._call(_experiments_create(body), idempotency_key, timeout)

    @operation("experiments_get")
    async def get(self, experiment_id: str, *, timeout: Timeout = None) -> ExperimentView:
        """One experiment with its arms."""
        return await self._call(_experiments_get(experiment_id), timeout=timeout)

    @operation("experiments_promote")
    async def promote(
        self, experiment_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ExperimentView:
        """Pin the arm's version to `production` and stop the experiment."""
        return await self._call(_experiments_promote(experiment_id, body), idempotency_key, timeout)

    @operation("experiments_results")
    async def results(self, experiment_id: str, *, timeout: Timeout = None) -> ExperimentResults:
        """Per arm: completed calls, every metric with its 95 % interval, and the test against arm 0."""
        return await self._call(_experiments_results(experiment_id), timeout=timeout)

    @operation("experiments_start")
    async def start(
        self, experiment_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> ExperimentView:
        """Start a `draft` experiment; an agent runs at most one experiment at a time (`409 CONFLICT`)."""
        return await self._call(_experiments_start(experiment_id), idempotency_key, timeout)

    @operation("experiments_stop")
    async def stop(
        self, experiment_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> ExperimentView:
        """Stop a running experiment; calls go back to the agent's pinned version."""
        return await self._call(_experiments_stop(experiment_id), idempotency_key, timeout)


class Agents(SyncResource):
    """Agents (blocking)."""

    @cached_property
    def versions(self) -> AgentVersions:
        """``versions`` operations."""
        return AgentVersions(self._client)

    @cached_property
    def experiments(self) -> AgentExperiments:
        """``experiments`` operations."""
        return AgentExperiments(self._client)

    @operation("agents_list")
    def list(self, **params: Any) -> SyncCursorPage[AgentView]:
        """The org's agents, newest first."""
        return self._page(_agents_list(params))

    @operation("agents_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentView:
        """Create an agent without versions or pins."""
        return self._call(_agents_create(body), idempotency_key, timeout)

    @operation("agents_delete")
    def delete(self, agent_id: str, *, timeout: Timeout = None, **params: Any) -> AgentDeleted:
        """Soft-delete an agent no live number, widget or running experiment uses (`409 CONFLICT`
        otherwise).
        """
        return self._call(_agents_delete(agent_id, params), timeout=timeout)

    @operation("agents_get")
    def get(self, agent_id: str, *, timeout: Timeout = None) -> AgentView:
        """One agent with its environment pins."""
        return self._call(_agents_get(agent_id), timeout=timeout)

    @operation("agents_update")
    def update(self, agent_id: str, *, timeout: Timeout = None, **body: Any) -> AgentView:
        """Change the agent's name or description."""
        return self._call(_agents_update(agent_id, body), timeout=timeout)

    @operation("agents_pins")
    def pins(self, agent_id: str, *, timeout: Timeout = None, **body: Any) -> AgentView:
        """Pin versions to `production`/`staging`: an omitted key keeps its pin, `null` removes it."""
        return self._call(_agents_pins(agent_id, body), timeout=timeout)

    @operation("agents_resolve")
    def resolve(
        self, agent_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentResolved:
        """The version a Send Call with this `agent_version` would run (debug, no side effects)."""
        return self._call(_agents_resolve(agent_id, body), idempotency_key, timeout)


class AsyncAgents(AsyncResource):
    """Agents (asyncio)."""

    @cached_property
    def versions(self) -> AsyncAgentVersions:
        """``versions`` operations."""
        return AsyncAgentVersions(self._client)

    @cached_property
    def experiments(self) -> AsyncAgentExperiments:
        """``experiments`` operations."""
        return AsyncAgentExperiments(self._client)

    @operation("agents_list")
    async def list(self, **params: Any) -> AsyncCursorPage[AgentView]:
        """The org's agents, newest first."""
        return await self._page(_agents_list(params))

    @operation("agents_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentView:
        """Create an agent without versions or pins."""
        return await self._call(_agents_create(body), idempotency_key, timeout)

    @operation("agents_delete")
    async def delete(self, agent_id: str, *, timeout: Timeout = None, **params: Any) -> AgentDeleted:
        """Soft-delete an agent no live number, widget or running experiment uses (`409 CONFLICT`
        otherwise).
        """
        return await self._call(_agents_delete(agent_id, params), timeout=timeout)

    @operation("agents_get")
    async def get(self, agent_id: str, *, timeout: Timeout = None) -> AgentView:
        """One agent with its environment pins."""
        return await self._call(_agents_get(agent_id), timeout=timeout)

    @operation("agents_update")
    async def update(self, agent_id: str, *, timeout: Timeout = None, **body: Any) -> AgentView:
        """Change the agent's name or description."""
        return await self._call(_agents_update(agent_id, body), timeout=timeout)

    @operation("agents_pins")
    async def pins(self, agent_id: str, *, timeout: Timeout = None, **body: Any) -> AgentView:
        """Pin versions to `production`/`staging`: an omitted key keeps its pin, `null` removes it."""
        return await self._call(_agents_pins(agent_id, body), timeout=timeout)

    @operation("agents_resolve")
    async def resolve(
        self, agent_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentResolved:
        """The version a Send Call with this `agent_version` would run (debug, no side effects)."""
        return await self._call(_agents_resolve(agent_id, body), idempotency_key, timeout)
