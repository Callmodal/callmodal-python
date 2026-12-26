"""``client.org``: the org, its members, invitations, secrets, settings, SSO, LLM provider and sub-accounts
(specs/26 §2.2; specs/04).
"""

from __future__ import annotations

import builtins
from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal.models import (
    IntegrationConnectionView,
    IntegrationDisconnected,
    IntegrationStarted,
    IntegrationToolCreated,
    IntegrationView,
    InvitationRevoked,
    InvitationView,
    MemberRemoved,
    MemberView,
    MeView,
    OrgLlmProviderDeleted,
    OrgLlmProviderView,
    OrgSecretDeleted,
    OrgSecretView,
    OrgSettings,
    OrgView,
    OwnershipTransferred,
    SsoConnectionDeleted,
    SsoConnectionView,
    SubAccountCreated,
    SubAccountList,
    SubAccountResult,
)

from ._base import AsyncResource, Req, SyncResource, Timeout, data, data_list, fields, model, path

__all__ = [
    "AsyncOrg",
    "AsyncOrgIntegrations",
    "AsyncOrgInvitations",
    "AsyncOrgLlmProvider",
    "AsyncOrgMembers",
    "AsyncOrgSecrets",
    "AsyncOrgSettingsResource",
    "AsyncOrgSso",
    "AsyncOrgSubAccounts",
    "Org",
    "OrgIntegrations",
    "OrgInvitations",
    "OrgLlmProvider",
    "OrgMembers",
    "OrgSecrets",
    "OrgSettingsResource",
    "OrgSso",
    "OrgSubAccounts",
]


def _me_get() -> Req[MeView]:
    return Req("GET", "/v1/me", data(MeView))


def _org_get() -> Req[OrgView]:
    return Req("GET", "/v1/org", data(OrgView))


def _org_update(values: dict[str, Any]) -> Req[OrgView]:
    return Req("PATCH", "/v1/org", data(OrgView), json=fields(values))


def _org_transfer_ownership(values: dict[str, Any]) -> Req[OwnershipTransferred]:
    return Req("POST", "/v1/org/transfer-ownership", data(OwnershipTransferred), json=fields(values))


def _org_llm_provider_delete() -> Req[OrgLlmProviderDeleted]:
    return Req("DELETE", "/v1/org/llm-provider", data(OrgLlmProviderDeleted))


def _org_llm_provider_get() -> Req[OrgLlmProviderView]:
    return Req("GET", "/v1/org/llm-provider", data(OrgLlmProviderView))


def _org_llm_provider_put(values: dict[str, Any]) -> Req[OrgLlmProviderView]:
    return Req("PUT", "/v1/org/llm-provider", data(OrgLlmProviderView), json=fields(values))


def _org_members_list() -> Req[builtins.list[MemberView]]:
    return Req("GET", "/v1/org/members", data_list(MemberView))


def _org_members_remove(user_id: str) -> Req[MemberRemoved]:
    return Req("DELETE", path("/v1/org/members/{user_id}", user_id=user_id), data(MemberRemoved))


def _org_members_update(user_id: str, values: dict[str, Any]) -> Req[MemberView]:
    return Req(
        "PATCH", path("/v1/org/members/{user_id}", user_id=user_id), data(MemberView), json=fields(values)
    )


def _org_invitations_list() -> Req[builtins.list[InvitationView]]:
    return Req("GET", "/v1/org/members/invitations", data_list(InvitationView))


def _org_invitations_create(values: dict[str, Any]) -> Req[InvitationView]:
    return Req("POST", "/v1/org/members/invitations", data(InvitationView), json=fields(values))


def _org_invitations_revoke(invitation_id: str) -> Req[InvitationRevoked]:
    return Req(
        "DELETE",
        path("/v1/org/members/invitations/{invitation_id}", invitation_id=invitation_id),
        data(InvitationRevoked),
    )


def _integrations_list() -> Req[builtins.list[IntegrationView]]:
    return Req("GET", "/v1/org/integrations", data_list(IntegrationView))


def _integrations_start(values: dict[str, Any]) -> Req[IntegrationStarted]:
    return Req("POST", "/v1/org/integrations/start", data(IntegrationStarted), json=fields(values))


def _integrations_callback(values: dict[str, Any]) -> Req[IntegrationConnectionView]:
    return Req("POST", "/v1/org/integrations/callback", data(IntegrationConnectionView), json=fields(values))


def _integrations_connect_api_key(values: dict[str, Any]) -> Req[IntegrationConnectionView]:
    return Req("POST", "/v1/org/integrations/api-key", data(IntegrationConnectionView), json=fields(values))


def _integrations_connection_get(connection_id: str) -> Req[IntegrationConnectionView]:
    return Req(
        "GET",
        path("/v1/org/integrations/connections/{connection_id}", connection_id=connection_id),
        data(IntegrationConnectionView),
    )


def _integrations_disconnect(connection_id: str) -> Req[IntegrationDisconnected]:
    return Req(
        "DELETE",
        path("/v1/org/integrations/connections/{connection_id}", connection_id=connection_id),
        data(IntegrationDisconnected),
    )


def _integrations_tool_create(connection_id: str, values: dict[str, Any]) -> Req[IntegrationToolCreated]:
    return Req(
        "POST",
        path("/v1/org/integrations/connections/{connection_id}/tools", connection_id=connection_id),
        data(IntegrationToolCreated),
        json=fields(values),
    )


def _org_secrets_list() -> Req[builtins.list[OrgSecretView]]:
    return Req("GET", "/v1/org/secrets", data_list(OrgSecretView))


def _org_secrets_delete(name: str) -> Req[OrgSecretDeleted]:
    return Req("DELETE", path("/v1/org/secrets/{name}", name=name), data(OrgSecretDeleted))


def _org_secrets_get(name: str) -> Req[OrgSecretView]:
    return Req("GET", path("/v1/org/secrets/{name}", name=name), data(OrgSecretView))


def _org_secrets_put(name: str, values: dict[str, Any]) -> Req[OrgSecretView]:
    return Req("PUT", path("/v1/org/secrets/{name}", name=name), data(OrgSecretView), json=fields(values))


def _org_settings_get() -> Req[OrgSettings]:
    return Req("GET", "/v1/org/settings", data(OrgSettings))


def _org_settings_update(values: dict[str, Any]) -> Req[OrgSettings]:
    return Req("PATCH", "/v1/org/settings", data(OrgSettings), json=fields(values))


def _org_sso_delete() -> Req[SsoConnectionDeleted]:
    return Req("DELETE", "/v1/org/sso", data(SsoConnectionDeleted))


def _org_sso_get() -> Req[SsoConnectionView]:
    return Req("GET", "/v1/org/sso", data(SsoConnectionView))


def _org_sso_put(values: dict[str, Any]) -> Req[SsoConnectionView]:
    return Req("PUT", "/v1/org/sso", data(SsoConnectionView), json=fields(values))


def _orgs_list() -> Req[SubAccountList]:
    return Req("GET", "/v1/orgs", model(SubAccountList))


def _orgs_create(values: dict[str, Any]) -> Req[SubAccountCreated]:
    return Req("POST", "/v1/orgs/create", model(SubAccountCreated), json=fields(values))


def _orgs_get(org_id: str) -> Req[SubAccountResult]:
    return Req("GET", path("/v1/orgs/{org_id}", org_id=org_id), model(SubAccountResult))


def _orgs_reactivate(org_id: str) -> Req[SubAccountResult]:
    return Req("POST", path("/v1/orgs/{org_id}/reactivate", org_id=org_id), model(SubAccountResult))


def _orgs_suspend(org_id: str) -> Req[SubAccountResult]:
    return Req("POST", path("/v1/orgs/{org_id}/suspend", org_id=org_id), model(SubAccountResult))


class OrgLlmProvider(SyncResource):
    """The org's LLM provider (blocking)."""

    @operation("org_llm_provider_delete")
    def delete(self, *, timeout: Timeout = None) -> OrgLlmProviderDeleted:
        """Remove the org's LLM provider (calls go back to the platform provider)."""
        return self._call(_org_llm_provider_delete(), timeout=timeout)

    @operation("org_llm_provider_get")
    def get(self, *, timeout: Timeout = None) -> OrgLlmProviderView:
        """The org's LLM provider (never its API key)."""
        return self._call(_org_llm_provider_get(), timeout=timeout)

    @operation("org_llm_provider_put")
    def put(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgLlmProviderView:
        """Create or replace the org's LLM provider after probing it."""
        return self._call(_org_llm_provider_put(body), idempotency_key, timeout)


class AsyncOrgLlmProvider(AsyncResource):
    """The org's LLM provider (asyncio)."""

    @operation("org_llm_provider_delete")
    async def delete(self, *, timeout: Timeout = None) -> OrgLlmProviderDeleted:
        """Remove the org's LLM provider (calls go back to the platform provider)."""
        return await self._call(_org_llm_provider_delete(), timeout=timeout)

    @operation("org_llm_provider_get")
    async def get(self, *, timeout: Timeout = None) -> OrgLlmProviderView:
        """The org's LLM provider (never its API key)."""
        return await self._call(_org_llm_provider_get(), timeout=timeout)

    @operation("org_llm_provider_put")
    async def put(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgLlmProviderView:
        """Create or replace the org's LLM provider after probing it."""
        return await self._call(_org_llm_provider_put(body), idempotency_key, timeout)


class OrgMembers(SyncResource):
    """Org members (blocking)."""

    @operation("org_members_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[MemberView]:
        """Every member of the org, oldest membership first."""
        return self._call(_org_members_list(), timeout=timeout)

    @operation("org_members_remove")
    def remove(self, user_id: str, *, timeout: Timeout = None) -> MemberRemoved:
        """Remove a member (also oneself); owners can be removed only by owners, and the last owner stays."""
        return self._call(_org_members_remove(user_id), timeout=timeout)

    @operation("org_members_update")
    def update(
        self, user_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemberView:
        """Change a member's role; owners can be made or demoted only by owners, and the last owner stays."""
        return self._call(_org_members_update(user_id, body), idempotency_key, timeout)


class AsyncOrgMembers(AsyncResource):
    """Org members (asyncio)."""

    @operation("org_members_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[MemberView]:
        """Every member of the org, oldest membership first."""
        return await self._call(_org_members_list(), timeout=timeout)

    @operation("org_members_remove")
    async def remove(self, user_id: str, *, timeout: Timeout = None) -> MemberRemoved:
        """Remove a member (also oneself); owners can be removed only by owners, and the last owner stays."""
        return await self._call(_org_members_remove(user_id), timeout=timeout)

    @operation("org_members_update")
    async def update(
        self, user_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> MemberView:
        """Change a member's role; owners can be made or demoted only by owners, and the last owner stays."""
        return await self._call(_org_members_update(user_id, body), idempotency_key, timeout)


class OrgIntegrations(SyncResource):
    """Connections to other services, such as Slack."""

    @operation("integrations_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[IntegrationView]:
        """Every provider, whether it is configured, and the org's connections to it."""
        return self._call(_integrations_list(), timeout=timeout)

    @operation("integrations_start")
    def start(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> IntegrationStarted:
        """Begin an OAuth connection: returns the provider's authorize URL for the signed-in user to open."""
        return self._call(_integrations_start(body), idempotency_key, timeout)

    @operation("integrations_callback")
    def callback(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> IntegrationConnectionView:
        """Finish an OAuth connection with the ``code`` and ``state`` the provider sent back."""
        return self._call(_integrations_callback(body), idempotency_key, timeout)

    @operation("integrations_connect_api_key")
    def connect_api_key(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> IntegrationConnectionView:
        """Connect a provider that signs in with an API key; it is stored encrypted and never returned."""
        return self._call(_integrations_connect_api_key(body), idempotency_key, timeout)

    @operation("integrations_connection_get")
    def get_connection(self, connection_id: str, *, timeout: Timeout = None) -> IntegrationConnectionView:
        """One connection: its account, granted scopes and status. Tokens are never returned."""
        return self._call(_integrations_connection_get(connection_id), timeout=timeout)

    @operation("integrations_disconnect")
    def disconnect(self, connection_id: str, *, timeout: Timeout = None) -> IntegrationDisconnected:
        """Revoke the connection at the provider where it can be revoked, then delete its tokens."""
        return self._call(_integrations_disconnect(connection_id), timeout=timeout)

    @operation("integrations_tool_create")
    def create_tool(
        self,
        connection_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> IntegrationToolCreated:
        """Create a tool that runs one of the provider's actions through this connection."""
        return self._call(_integrations_tool_create(connection_id, body), idempotency_key, timeout)


class AsyncOrgIntegrations(AsyncResource):
    """Connections to other services, such as Slack (asyncio)."""

    @operation("integrations_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[IntegrationView]:
        """Every provider, whether it is configured, and the org's connections to it."""
        return await self._call(_integrations_list(), timeout=timeout)

    @operation("integrations_start")
    async def start(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> IntegrationStarted:
        """Begin an OAuth connection: returns the provider's authorize URL for the signed-in user to open."""
        return await self._call(_integrations_start(body), idempotency_key, timeout)

    @operation("integrations_callback")
    async def callback(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> IntegrationConnectionView:
        """Finish an OAuth connection with the ``code`` and ``state`` the provider sent back."""
        return await self._call(_integrations_callback(body), idempotency_key, timeout)

    @operation("integrations_connect_api_key")
    async def connect_api_key(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> IntegrationConnectionView:
        """Connect a provider that signs in with an API key; it is stored encrypted and never returned."""
        return await self._call(_integrations_connect_api_key(body), idempotency_key, timeout)

    @operation("integrations_connection_get")
    async def get_connection(
        self, connection_id: str, *, timeout: Timeout = None
    ) -> IntegrationConnectionView:
        """One connection: its account, granted scopes and status. Tokens are never returned."""
        return await self._call(_integrations_connection_get(connection_id), timeout=timeout)

    @operation("integrations_disconnect")
    async def disconnect(self, connection_id: str, *, timeout: Timeout = None) -> IntegrationDisconnected:
        """Revoke the connection at the provider where it can be revoked, then delete its tokens."""
        return await self._call(_integrations_disconnect(connection_id), timeout=timeout)

    @operation("integrations_tool_create")
    async def create_tool(
        self,
        connection_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> IntegrationToolCreated:
        """Create a tool that runs one of the provider's actions through this connection."""
        return await self._call(_integrations_tool_create(connection_id, body), idempotency_key, timeout)


class OrgInvitations(SyncResource):
    """Member invitations (blocking)."""

    @operation("org_invitations_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[InvitationView]:
        """Every unaccepted invitation, newest first; expired ones are listed with ``status: "expired"``."""
        return self._call(_org_invitations_list(), timeout=timeout)

    @operation("org_invitations_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InvitationView:
        """Invite an email address into the org (7 days, single use); only owners can invite owners."""
        return self._call(_org_invitations_create(body), idempotency_key, timeout)

    @operation("org_invitations_revoke")
    def revoke(self, invitation_id: str, *, timeout: Timeout = None) -> InvitationRevoked:
        """Revoke an unaccepted invitation, so its link stops working; owner invitations only by owners."""
        return self._call(_org_invitations_revoke(invitation_id), timeout=timeout)


class AsyncOrgInvitations(AsyncResource):
    """Member invitations (asyncio)."""

    @operation("org_invitations_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[InvitationView]:
        """Every unaccepted invitation, newest first; expired ones are listed with ``status: "expired"``."""
        return await self._call(_org_invitations_list(), timeout=timeout)

    @operation("org_invitations_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InvitationView:
        """Invite an email address into the org (7 days, single use); only owners can invite owners."""
        return await self._call(_org_invitations_create(body), idempotency_key, timeout)

    @operation("org_invitations_revoke")
    async def revoke(self, invitation_id: str, *, timeout: Timeout = None) -> InvitationRevoked:
        """Revoke an unaccepted invitation, so its link stops working; owner invitations only by owners."""
        return await self._call(_org_invitations_revoke(invitation_id), timeout=timeout)


class OrgSecrets(SyncResource):
    """Org secrets (blocking)."""

    @operation("org_secrets_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[OrgSecretView]:
        """The names of the org's secrets, sorted (never their values)."""
        return self._call(_org_secrets_list(), timeout=timeout)

    @operation("org_secrets_delete")
    def delete(self, name: str, *, timeout: Timeout = None) -> OrgSecretDeleted:
        """Remove the secret ``name``."""
        return self._call(_org_secrets_delete(name), timeout=timeout)

    @operation("org_secrets_get")
    def get(self, name: str, *, timeout: Timeout = None) -> OrgSecretView:
        """One secret's name and timestamps."""
        return self._call(_org_secrets_get(name), timeout=timeout)

    @operation("org_secrets_put")
    def put(
        self, name: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgSecretView:
        """Create the secret ``name`` or replace its value."""
        return self._call(_org_secrets_put(name, body), idempotency_key, timeout)


class AsyncOrgSecrets(AsyncResource):
    """Org secrets (asyncio)."""

    @operation("org_secrets_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[OrgSecretView]:
        """The names of the org's secrets, sorted (never their values)."""
        return await self._call(_org_secrets_list(), timeout=timeout)

    @operation("org_secrets_delete")
    async def delete(self, name: str, *, timeout: Timeout = None) -> OrgSecretDeleted:
        """Remove the secret ``name``."""
        return await self._call(_org_secrets_delete(name), timeout=timeout)

    @operation("org_secrets_get")
    async def get(self, name: str, *, timeout: Timeout = None) -> OrgSecretView:
        """One secret's name and timestamps."""
        return await self._call(_org_secrets_get(name), timeout=timeout)

    @operation("org_secrets_put")
    async def put(
        self, name: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgSecretView:
        """Create the secret ``name`` or replace its value."""
        return await self._call(_org_secrets_put(name, body), idempotency_key, timeout)


class OrgSettingsResource(SyncResource):
    """Org settings (blocking)."""

    @operation("org_settings_get")
    def get(self, *, timeout: Timeout = None) -> OrgSettings:
        """Every org setting, defaults filled for the ones never set."""
        return self._call(_org_settings_get(), timeout=timeout)

    @operation("org_settings_update")
    def update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgSettings:
        """Change org settings: omitted keys stay unchanged, groups merge key by key, other values are
        replaced.
        """
        return self._call(_org_settings_update(body), idempotency_key, timeout)


class AsyncOrgSettingsResource(AsyncResource):
    """Org settings (asyncio)."""

    @operation("org_settings_get")
    async def get(self, *, timeout: Timeout = None) -> OrgSettings:
        """Every org setting, defaults filled for the ones never set."""
        return await self._call(_org_settings_get(), timeout=timeout)

    @operation("org_settings_update")
    async def update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgSettings:
        """Change org settings: omitted keys stay unchanged, groups merge key by key, other values are
        replaced.
        """
        return await self._call(_org_settings_update(body), idempotency_key, timeout)


class OrgSso(SyncResource):
    """OIDC connection (blocking)."""

    @operation("org_sso_delete")
    def delete(self, *, timeout: Timeout = None) -> SsoConnectionDeleted:
        """Remove the org's OIDC connection."""
        return self._call(_org_sso_delete(), timeout=timeout)

    @operation("org_sso_get")
    def get(self, *, timeout: Timeout = None) -> SsoConnectionView:
        """The org's OIDC connection (never its client secret)."""
        return self._call(_org_sso_get(), timeout=timeout)

    @operation("org_sso_put")
    def put(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SsoConnectionView:
        """Create or replace the org's OIDC connection after validating the issuer's discovery document."""
        return self._call(_org_sso_put(body), idempotency_key, timeout)


class AsyncOrgSso(AsyncResource):
    """OIDC connection (asyncio)."""

    @operation("org_sso_delete")
    async def delete(self, *, timeout: Timeout = None) -> SsoConnectionDeleted:
        """Remove the org's OIDC connection."""
        return await self._call(_org_sso_delete(), timeout=timeout)

    @operation("org_sso_get")
    async def get(self, *, timeout: Timeout = None) -> SsoConnectionView:
        """The org's OIDC connection (never its client secret)."""
        return await self._call(_org_sso_get(), timeout=timeout)

    @operation("org_sso_put")
    async def put(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SsoConnectionView:
        """Create or replace the org's OIDC connection after validating the issuer's discovery document."""
        return await self._call(_org_sso_put(body), idempotency_key, timeout)


class OrgSubAccounts(SyncResource):
    """Sub-accounts (blocking)."""

    @operation("orgs_list")
    def list(self, *, timeout: Timeout = None) -> SubAccountList:
        """Every direct sub-account of this org, oldest first."""
        return self._call(_orgs_list(), timeout=timeout)

    @operation("orgs_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SubAccountCreated:
        """Create a sub-account with its own API key, optionally funded from this org's available credits."""
        return self._call(_orgs_create(body), idempotency_key, timeout)

    @operation("orgs_get")
    def get(self, org_id: str, *, timeout: Timeout = None) -> SubAccountResult:
        """One direct sub-account of this org."""
        return self._call(_orgs_get(org_id), timeout=timeout)

    @operation("orgs_reactivate")
    def reactivate(self, org_id: str, *, timeout: Timeout = None) -> SubAccountResult:
        """Reactivate a suspended sub-account."""
        return self._call(_orgs_reactivate(org_id), timeout=timeout)

    @operation("orgs_suspend")
    def suspend(self, org_id: str, *, timeout: Timeout = None) -> SubAccountResult:
        """Suspend a sub-account: its keys and members may only read until it is reactivated."""
        return self._call(_orgs_suspend(org_id), timeout=timeout)


class AsyncOrgSubAccounts(AsyncResource):
    """Sub-accounts (asyncio)."""

    @operation("orgs_list")
    async def list(self, *, timeout: Timeout = None) -> SubAccountList:
        """Every direct sub-account of this org, oldest first."""
        return await self._call(_orgs_list(), timeout=timeout)

    @operation("orgs_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SubAccountCreated:
        """Create a sub-account with its own API key, optionally funded from this org's available credits."""
        return await self._call(_orgs_create(body), idempotency_key, timeout)

    @operation("orgs_get")
    async def get(self, org_id: str, *, timeout: Timeout = None) -> SubAccountResult:
        """One direct sub-account of this org."""
        return await self._call(_orgs_get(org_id), timeout=timeout)

    @operation("orgs_reactivate")
    async def reactivate(self, org_id: str, *, timeout: Timeout = None) -> SubAccountResult:
        """Reactivate a suspended sub-account."""
        return await self._call(_orgs_reactivate(org_id), timeout=timeout)

    @operation("orgs_suspend")
    async def suspend(self, org_id: str, *, timeout: Timeout = None) -> SubAccountResult:
        """Suspend a sub-account: its keys and members may only read until it is reactivated."""
        return await self._call(_orgs_suspend(org_id), timeout=timeout)


class Org(SyncResource):
    """The org (blocking)."""

    @cached_property
    def llm_provider(self) -> OrgLlmProvider:
        """The org's own OpenAI-compatible LLM provider."""
        return OrgLlmProvider(self._client)

    @cached_property
    def members(self) -> OrgMembers:
        """Members."""
        return OrgMembers(self._client)

    @cached_property
    def integrations(self) -> OrgIntegrations:
        """Connections to other services."""
        return OrgIntegrations(self._client)

    @cached_property
    def invitations(self) -> OrgInvitations:
        """Member invitations."""
        return OrgInvitations(self._client)

    @cached_property
    def secrets(self) -> OrgSecrets:
        """Org secrets (``{{secrets.NAME}}``)."""
        return OrgSecrets(self._client)

    @cached_property
    def settings(self) -> OrgSettingsResource:
        """Org settings."""
        return OrgSettingsResource(self._client)

    @cached_property
    def sso(self) -> OrgSso:
        """The org's OIDC single sign-on connection."""
        return OrgSso(self._client)

    @cached_property
    def sub_accounts(self) -> OrgSubAccounts:
        """Sub-accounts (compat ``/v1/orgs``)."""
        return OrgSubAccounts(self._client)

    @operation("me_get")
    def me(self, *, timeout: Timeout = None) -> MeView:
        """The calling principal: user or API key, the org it acts in, role, scopes and permissions;
        `acting_parent_org_id` is the parent org while a parent principal acts on a sub-account.
        """
        return self._call(_me_get(), timeout=timeout)

    @operation("org_get")
    def get(self, *, timeout: Timeout = None) -> OrgView:
        """The org with its effective limits (plan values overlaid by overrides) and balance in dollars."""
        return self._call(_org_get(), timeout=timeout)

    @operation("org_update")
    def update(self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any) -> OrgView:
        """Rename the org, change its retention, or change settings (as `PATCH /v1/org/settings`);
        `retention_days`, `recording_retention_days`, and compliance settings also need the
        `org.compliance` permission.
        """
        return self._call(_org_update(body), idempotency_key, timeout)

    @operation("org_transfer_ownership")
    def transfer_ownership(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OwnershipTransferred:
        """Make another member an owner and the calling owner an admin; needs a sign-in in the last 10
        minutes.
        """
        return self._call(_org_transfer_ownership(body), idempotency_key, timeout)


class AsyncOrg(AsyncResource):
    """The org (asyncio)."""

    @cached_property
    def llm_provider(self) -> AsyncOrgLlmProvider:
        """The org's own OpenAI-compatible LLM provider."""
        return AsyncOrgLlmProvider(self._client)

    @cached_property
    def members(self) -> AsyncOrgMembers:
        """Members."""
        return AsyncOrgMembers(self._client)

    @cached_property
    def integrations(self) -> AsyncOrgIntegrations:
        """Connections to other services."""
        return AsyncOrgIntegrations(self._client)

    @cached_property
    def invitations(self) -> AsyncOrgInvitations:
        """Member invitations."""
        return AsyncOrgInvitations(self._client)

    @cached_property
    def secrets(self) -> AsyncOrgSecrets:
        """Org secrets (``{{secrets.NAME}}``)."""
        return AsyncOrgSecrets(self._client)

    @cached_property
    def settings(self) -> AsyncOrgSettingsResource:
        """Org settings."""
        return AsyncOrgSettingsResource(self._client)

    @cached_property
    def sso(self) -> AsyncOrgSso:
        """The org's OIDC single sign-on connection."""
        return AsyncOrgSso(self._client)

    @cached_property
    def sub_accounts(self) -> AsyncOrgSubAccounts:
        """Sub-accounts (compat ``/v1/orgs``)."""
        return AsyncOrgSubAccounts(self._client)

    @operation("me_get")
    async def me(self, *, timeout: Timeout = None) -> MeView:
        """The calling principal: user or API key, the org it acts in, role, scopes and permissions;
        `acting_parent_org_id` is the parent org while a parent principal acts on a sub-account.
        """
        return await self._call(_me_get(), timeout=timeout)

    @operation("org_get")
    async def get(self, *, timeout: Timeout = None) -> OrgView:
        """The org with its effective limits (plan values overlaid by overrides) and balance in dollars."""
        return await self._call(_org_get(), timeout=timeout)

    @operation("org_update")
    async def update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OrgView:
        """Rename the org, change its retention, or change settings (as `PATCH /v1/org/settings`);
        `retention_days`, `recording_retention_days`, and compliance settings also need the
        `org.compliance` permission.
        """
        return await self._call(_org_update(body), idempotency_key, timeout)

    @operation("org_transfer_ownership")
    async def transfer_ownership(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> OwnershipTransferred:
        """Make another member an owner and the calling owner an admin; needs a sign-in in the last 10
        minutes.
        """
        return await self._call(_org_transfer_ownership(body), idempotency_key, timeout)
