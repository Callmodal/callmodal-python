"""``client.api_keys``: API keys and agent onboarding key requests (specs/26 §2.2; specs/04)."""

from __future__ import annotations

import builtins
from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal.models import AgentKeyPoll, AgentKeyRequestCreated, ApiKeyCreated, ApiKeyView

from ._base import AsyncResource, Req, SyncResource, Timeout, data, data_list, fields, path

__all__ = ["ApiKeyAgentOnboarding", "ApiKeys", "AsyncApiKeyAgentOnboarding", "AsyncApiKeys"]


def _api_keys_list() -> Req[builtins.list[ApiKeyView]]:
    return Req("GET", "/v1/api_keys", data_list(ApiKeyView))


def _api_keys_create(values: dict[str, Any]) -> Req[ApiKeyCreated]:
    return Req("POST", "/v1/api_keys", data(ApiKeyCreated), json=fields(values))


def _api_keys_update(key_id: str, values: dict[str, Any]) -> Req[ApiKeyView]:
    return Req("PATCH", path("/v1/api_keys/{key_id}", key_id=key_id), data(ApiKeyView), json=fields(values))


def _api_keys_revoke(key_id: str) -> Req[ApiKeyView]:
    return Req("POST", path("/v1/api_keys/{key_id}/revoke", key_id=key_id), data(ApiKeyView))


def _api_keys_roll(key_id: str, values: dict[str, Any]) -> Req[ApiKeyCreated]:
    return Req(
        "POST", path("/v1/api_keys/{key_id}/roll", key_id=key_id), data(ApiKeyCreated), json=fields(values)
    )


def _agent_onboarding_keys_create(values: dict[str, Any]) -> Req[AgentKeyRequestCreated]:
    return Req("POST", "/v1/agent-onboarding/keys", data(AgentKeyRequestCreated), json=fields(values))


def _agent_onboarding_keys_get(request_id: str, poll_secret: str) -> Req[AgentKeyPoll]:
    return Req(
        "GET",
        path("/v1/agent-onboarding/keys/{request_id}", request_id=request_id),
        data(AgentKeyPoll),
        headers={"X-Poll-Secret": poll_secret},
    )


class ApiKeyAgentOnboarding(SyncResource):
    """Agent onboarding key requests (blocking)."""

    @operation("agent_onboarding_keys_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentKeyRequestCreated:
        """Ask the human at ``email`` to approve a scoped test key; poll ``poll_url`` for the outcome."""
        return self._call(_agent_onboarding_keys_create(body), idempotency_key, timeout)

    @operation("agent_onboarding_keys_get")
    def get(self, request_id: str, *, poll_secret: str, timeout: Timeout = None) -> AgentKeyPoll:
        """The request's status; the first poll after approval also carries the plaintext ``key``.

        ``poll_secret`` is the one ``create`` returned (sent as ``X-Poll-Secret``).
        """
        return self._call(_agent_onboarding_keys_get(request_id, poll_secret), timeout=timeout)


class AsyncApiKeyAgentOnboarding(AsyncResource):
    """Agent onboarding key requests (asyncio)."""

    @operation("agent_onboarding_keys_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AgentKeyRequestCreated:
        """Ask the human at ``email`` to approve a scoped test key; poll ``poll_url`` for the outcome."""
        return await self._call(_agent_onboarding_keys_create(body), idempotency_key, timeout)

    @operation("agent_onboarding_keys_get")
    async def get(self, request_id: str, *, poll_secret: str, timeout: Timeout = None) -> AgentKeyPoll:
        """The request's status; the first poll after approval also carries the plaintext ``key``.

        ``poll_secret`` is the one ``create`` returned (sent as ``X-Poll-Secret``).
        """
        return await self._call(_agent_onboarding_keys_get(request_id, poll_secret), timeout=timeout)


class ApiKeys(SyncResource):
    """API keys (blocking)."""

    @cached_property
    def agent_onboarding(self) -> ApiKeyAgentOnboarding:
        """Agent onboarding key requests (public: approved by a human by email)."""
        return ApiKeyAgentOnboarding(self._client)

    @operation("api_keys_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[ApiKeyView]:
        """Every API key of the org by prefix, revoked and expired ones included, oldest first."""
        return self._call(_api_keys_list(), timeout=timeout)

    @operation("api_keys_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ApiKeyCreated:
        """Create a key with scopes the caller holds; its plaintext ``key`` is returned only in this
        response.
        """
        return self._call(_api_keys_create(body), idempotency_key, timeout)

    @operation("api_keys_update")
    def update(
        self, key_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ApiKeyView:
        """Rename a key (revoked keys too); an empty body returns the key unchanged."""
        return self._call(_api_keys_update(key_id, body), idempotency_key, timeout)

    @operation("api_keys_revoke")
    def revoke(self, key_id: str, *, timeout: Timeout = None) -> ApiKeyView:
        """Revoke a key at once; revoking it again returns it with its first ``revoked_at``."""
        return self._call(_api_keys_revoke(key_id), timeout=timeout)

    @operation("api_keys_roll")
    def roll(
        self, key_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ApiKeyCreated:
        """Replace a key: a new key with the same name, scopes, and environment (plaintext only in this
        response); the old key expires after ``expire_old_in_hours`` unless it already expires sooner.
        """
        return self._call(_api_keys_roll(key_id, body), idempotency_key, timeout)


class AsyncApiKeys(AsyncResource):
    """API keys (asyncio)."""

    @cached_property
    def agent_onboarding(self) -> AsyncApiKeyAgentOnboarding:
        """Agent onboarding key requests (public: approved by a human by email)."""
        return AsyncApiKeyAgentOnboarding(self._client)

    @operation("api_keys_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[ApiKeyView]:
        """Every API key of the org by prefix, revoked and expired ones included, oldest first."""
        return await self._call(_api_keys_list(), timeout=timeout)

    @operation("api_keys_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ApiKeyCreated:
        """Create a key with scopes the caller holds; its plaintext ``key`` is returned only in this
        response.
        """
        return await self._call(_api_keys_create(body), idempotency_key, timeout)

    @operation("api_keys_update")
    async def update(
        self, key_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ApiKeyView:
        """Rename a key (revoked keys too); an empty body returns the key unchanged."""
        return await self._call(_api_keys_update(key_id, body), idempotency_key, timeout)

    @operation("api_keys_revoke")
    async def revoke(self, key_id: str, *, timeout: Timeout = None) -> ApiKeyView:
        """Revoke a key at once; revoking it again returns it with its first ``revoked_at``."""
        return await self._call(_api_keys_revoke(key_id), timeout=timeout)

    @operation("api_keys_roll")
    async def roll(
        self, key_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ApiKeyCreated:
        """Replace a key: a new key with the same name, scopes, and environment (plaintext only in this
        response); the old key expires after ``expire_old_in_hours`` unless it already expires sooner.
        """
        return await self._call(_api_keys_roll(key_id, body), idempotency_key, timeout)
