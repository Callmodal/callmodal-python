"""``client.accounts``: bring-your-own Telnyx accounts (specs/26 §2.2; specs/16)."""

from __future__ import annotations

from typing import Any

from callmodal._operations import operation
from callmodal.models import AccountCreatedResponse, AccountDeletedResponse, AccountsListResponse

from ._base import AsyncResource, Req, SyncResource, Timeout, fields, model

__all__ = ["Accounts", "AsyncAccounts"]


def _accounts_list() -> Req[AccountsListResponse]:
    return Req("GET", "/v1/accounts", model(AccountsListResponse))


def _accounts_create(values: dict[str, Any]) -> Req[AccountCreatedResponse]:
    return Req("POST", "/v1/accounts", model(AccountCreatedResponse), json=fields(values))


def _accounts_delete(values: dict[str, Any]) -> Req[AccountDeletedResponse]:
    return Req("POST", "/v1/accounts/delete", model(AccountDeletedResponse), json=fields(values))


class Accounts(SyncResource):
    """BYO Telnyx accounts (blocking)."""

    @operation("accounts_list")
    def list(self, *, timeout: Timeout = None) -> AccountsListResponse:
        """The org's BYO Telnyx accounts (deleted ones excluded), newest first, with their live number
        count.
        """
        return self._call(_accounts_list(), timeout=timeout)

    @operation("accounts_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AccountCreatedResponse:
        """Register a BYO Telnyx account: the key is checked against Telnyx (`400 INVALID_INPUT` when
        refused, `502 CARRIER_CONNECTION_ERROR` when unreachable), stored encrypted, and Call Control is
        set up in the account.
        """
        return self._call(_accounts_create(body), idempotency_key, timeout)

    @operation("accounts_delete")
    def delete(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AccountDeletedResponse:
        """Delete a BYO Telnyx account: its numbers are released and the resources created in it removed in
        the background.
        """
        return self._call(_accounts_delete(body), idempotency_key, timeout)


class AsyncAccounts(AsyncResource):
    """BYO Telnyx accounts (asyncio)."""

    @operation("accounts_list")
    async def list(self, *, timeout: Timeout = None) -> AccountsListResponse:
        """The org's BYO Telnyx accounts (deleted ones excluded), newest first, with their live number
        count.
        """
        return await self._call(_accounts_list(), timeout=timeout)

    @operation("accounts_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AccountCreatedResponse:
        """Register a BYO Telnyx account: the key is checked against Telnyx (`400 INVALID_INPUT` when
        refused, `502 CARRIER_CONNECTION_ERROR` when unreachable), stored encrypted, and Call Control is
        set up in the account.
        """
        return await self._call(_accounts_create(body), idempotency_key, timeout)

    @operation("accounts_delete")
    async def delete(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AccountDeletedResponse:
        """Delete a BYO Telnyx account: its numbers are released and the resources created in it removed in
        the background.
        """
        return await self._call(_accounts_delete(body), idempotency_key, timeout)
