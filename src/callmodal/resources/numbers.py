"""``client.numbers``: buying numbers, number pools, SIP trunks and inbound number configuration
(specs/26 §2.2; specs/16).
"""

from __future__ import annotations

import builtins
from functools import cached_property
from typing import Any

from pydantic import TypeAdapter

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    AvailableNumbersResponse,
    InboundDeleteResponse,
    InboundInsertResponse,
    InboundLabelResponse,
    InboundListResponse,
    InboundNumberResponse,
    InboundReleaseResponse,
    InboundSmsResponse,
    InboundUpdateResponse,
    NumberOrderPendingResponse,
    NumberPoolDeleted,
    NumberPoolDetail,
    NumberPoolView,
    NumberPurchasedResponse,
    SipTrunkCheckResult,
    SipTrunkCreated,
    SipTrunkCredentials,
    SipTrunkDeleted,
    SipTrunkDetail,
    SipTrunkNumbersAdded,
    SipTrunkView,
    TwilioNumberView,
)

from ._base import (
    AsyncResource,
    PageReq,
    Req,
    SyncResource,
    Timeout,
    data,
    data_list,
    fields,
    legacy_adapted,
    model,
    path,
)

__all__ = [
    "AsyncInboundNumbers",
    "AsyncNumberPools",
    "AsyncNumberSipTrunks",
    "AsyncNumbers",
    "InboundNumbers",
    "NumberPools",
    "NumberPurchase",
    "NumberSipTrunks",
    "Numbers",
]

# A purchase answers 200 with the configured number, or 202 while the carrier order is still pending.
NumberPurchase = NumberPurchasedResponse | NumberOrderPendingResponse
_PURCHASE: TypeAdapter[NumberPurchase] = TypeAdapter(NumberPurchase)


def _number_pools_list(params: dict[str, Any]) -> PageReq[NumberPoolView]:
    return PageReq("/v1/number_pools", NumberPoolView, fields(params))


def _number_pools_create(values: dict[str, Any]) -> Req[NumberPoolDetail]:
    return Req("POST", "/v1/number_pools", data(NumberPoolDetail), json=fields(values))


def _number_pools_get(pool_id: str) -> Req[NumberPoolDetail]:
    return Req("GET", path("/v1/number_pools/{pool_id}", pool_id=pool_id), data(NumberPoolDetail))


def _number_pools_update(pool_id: str, values: dict[str, Any]) -> Req[NumberPoolDetail]:
    return Req(
        "PATCH",
        path("/v1/number_pools/{pool_id}", pool_id=pool_id),
        data(NumberPoolDetail),
        json=fields(values),
    )


def _number_pools_delete(pool_id: str) -> Req[NumberPoolDeleted]:
    return Req("DELETE", path("/v1/number_pools/{pool_id}", pool_id=pool_id), data(NumberPoolDeleted))


def _number_pools_members_add(pool_id: str, values: dict[str, Any]) -> Req[NumberPoolDetail]:
    return Req(
        "POST",
        path("/v1/number_pools/{pool_id}/members", pool_id=pool_id),
        data(NumberPoolDetail),
        json=fields(values),
    )


def _number_pools_members_delete(pool_id: str, phone_number: str) -> Req[NumberPoolDetail]:
    return Req(
        "DELETE",
        path("/v1/number_pools/{pool_id}/members/{phone_number}", pool_id=pool_id, phone_number=phone_number),
        data(NumberPoolDetail),
    )


def _inbound_list(params: dict[str, Any]) -> Req[InboundListResponse]:
    return Req("GET", "/v1/inbound", model(InboundListResponse), params=fields(params))


def _inbound_insert(values: dict[str, Any]) -> Req[InboundInsertResponse]:
    return Req("POST", "/v1/inbound/insert", model(InboundInsertResponse), json=fields(values))


def _inbound_delete(values: dict[str, Any]) -> Req[InboundDeleteResponse]:
    return Req("POST", "/v1/inbound/delete", model(InboundDeleteResponse), json=fields(values))


def _inbound_get(phone_number: str) -> Req[InboundNumberResponse]:
    return Req(
        "GET", path("/v1/inbound/{phone_number}", phone_number=phone_number), model(InboundNumberResponse)
    )


def _inbound_update(phone_number: str, values: dict[str, Any]) -> Req[InboundUpdateResponse]:
    return Req(
        "POST",
        path("/v1/inbound/{phone_number}", phone_number=phone_number),
        model(InboundUpdateResponse),
        json=fields(values),
    )


def _inbound_release(phone_number: str) -> Req[InboundReleaseResponse]:
    return Req(
        "POST",
        path("/v1/inbound/{phone_number}/release", phone_number=phone_number),
        model(InboundReleaseResponse),
    )


def _inbound_sms_get(phone_number: str) -> Req[InboundSmsResponse]:
    return Req(
        "GET", path("/v1/inbound/{phone_number}/sms", phone_number=phone_number), model(InboundSmsResponse)
    )


def _inbound_sms_update(phone_number: str, values: dict[str, Any]) -> Req[InboundSmsResponse]:
    return Req(
        "POST",
        path("/v1/inbound/{phone_number}/sms", phone_number=phone_number),
        model(InboundSmsResponse),
        json=fields(values),
    )


def _inbound_update_label(values: dict[str, Any]) -> Req[InboundLabelResponse]:
    return Req("POST", "/inbound/update_label", model(InboundLabelResponse), json=fields(values))


def _inbound_update_label_v1(values: dict[str, Any]) -> Req[InboundLabelResponse]:
    return Req("POST", "/v1/inbound/update_label", model(InboundLabelResponse), json=fields(values))


def _numbers_available(params: dict[str, Any]) -> Req[AvailableNumbersResponse]:
    return Req("GET", "/v1/numbers/available", model(AvailableNumbersResponse), params=fields(params))


def _numbers_purchase(encrypted_key: str | None, values: dict[str, Any]) -> Req[NumberPurchase]:
    headers = {"encrypted_key": encrypted_key} if encrypted_key is not None else None
    return Req("POST", "/numbers/purchase", legacy_adapted(_PURCHASE), json=fields(values), headers=headers)


def _numbers_purchase_v1(encrypted_key: str | None, values: dict[str, Any]) -> Req[NumberPurchase]:
    headers = {"encrypted_key": encrypted_key} if encrypted_key is not None else None
    return Req(
        "POST", "/v1/numbers/purchase", legacy_adapted(_PURCHASE), json=fields(values), headers=headers
    )


def _sip_trunks_list() -> Req[builtins.list[SipTrunkView]]:
    return Req("GET", "/v1/sip_trunks", data_list(SipTrunkView))


def _sip_trunks_create(values: dict[str, Any]) -> Req[SipTrunkCreated]:
    return Req("POST", "/v1/sip_trunks", data(SipTrunkCreated), json=fields(values))


def _sip_trunks_get(trunk_id: str) -> Req[SipTrunkDetail]:
    return Req("GET", path("/v1/sip_trunks/{trunk_id}", trunk_id=trunk_id), data(SipTrunkDetail))


def _sip_trunks_update(trunk_id: str, values: dict[str, Any]) -> Req[SipTrunkDetail]:
    return Req(
        "PATCH",
        path("/v1/sip_trunks/{trunk_id}", trunk_id=trunk_id),
        data(SipTrunkDetail),
        json=fields(values),
    )


def _sip_trunks_delete(trunk_id: str) -> Req[SipTrunkDeleted]:
    return Req("DELETE", path("/v1/sip_trunks/{trunk_id}", trunk_id=trunk_id), data(SipTrunkDeleted))


def _sip_trunks_check(trunk_id: str) -> Req[SipTrunkCheckResult]:
    return Req(
        "POST",
        path("/v1/sip_trunks/{trunk_id}/check", trunk_id=trunk_id),
        data(SipTrunkCheckResult),
    )


def _sip_trunks_numbers_add(trunk_id: str, values: dict[str, Any]) -> Req[SipTrunkNumbersAdded]:
    return Req(
        "POST",
        path("/v1/sip_trunks/{trunk_id}/numbers", trunk_id=trunk_id),
        data(SipTrunkNumbersAdded),
        json=fields(values),
    )


def _sip_trunks_rotate_password(trunk_id: str) -> Req[SipTrunkCredentials]:
    return Req(
        "POST",
        path("/v1/sip_trunks/{trunk_id}/rotate_password", trunk_id=trunk_id),
        data(SipTrunkCredentials),
    )


def _sip_trunks_twilio_numbers(trunk_id: str, values: dict[str, Any]) -> Req[builtins.list[TwilioNumberView]]:
    return Req(
        "POST",
        path("/v1/sip_trunks/{trunk_id}/twilio_numbers", trunk_id=trunk_id),
        data_list(TwilioNumberView),
        json=fields(values),
    )


class NumberPools(SyncResource):
    """Number pools (blocking)."""

    @operation("number_pools_list")
    def list(self, **params: Any) -> SyncCursorPage[NumberPoolView]:
        """The org's number pools, newest first, with their member counts."""
        return self._page(_number_pools_list(params))

    @operation("number_pools_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberPoolDetail:
        """Create a pool (Enterprise plan, else `403 FEATURE_NOT_IN_PLAN`), optionally with members: active
        voice numbers of the org on the platform account (`400 INVALID_INPUT` otherwise). `409 CONFLICT`
        for a name the org already uses.
        """
        return self._call(_number_pools_create(body), idempotency_key, timeout)

    @operation("number_pools_get")
    def get(self, pool_id: str, *, timeout: Timeout = None) -> NumberPoolDetail:
        """One pool with its members, their last use, and today's (UTC) call counts."""
        return self._call(_number_pools_get(pool_id), timeout=timeout)

    @operation("number_pools_update")
    def update(
        self, pool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberPoolDetail:
        """Change any subset of name, strategy, and per-number daily cap."""
        return self._call(_number_pools_update(pool_id, body), idempotency_key, timeout)

    @operation("number_pools_delete")
    def delete(self, pool_id: str, *, timeout: Timeout = None) -> NumberPoolDeleted:
        """Delete a pool (its numbers stay); `409 CONFLICT` with `details.batch_id` while a batch that has
        not finished dials from it.
        """
        return self._call(_number_pools_delete(pool_id), timeout=timeout)

    @operation("number_pools_members_add")
    def members_add(
        self, pool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberPoolDetail:
        """Add active voice numbers of the org (platform account) to the pool; members already in it are
        kept as they are.
        """
        return self._call(_number_pools_members_add(pool_id, body), idempotency_key, timeout)

    @operation("number_pools_members_delete")
    def members_delete(self, pool_id: str, phone_number: str, *, timeout: Timeout = None) -> NumberPoolDetail:
        """Remove a number from the pool; `404 NOT_FOUND` when it is not a member."""
        return self._call(_number_pools_members_delete(pool_id, phone_number), timeout=timeout)


class AsyncNumberPools(AsyncResource):
    """Number pools (asyncio)."""

    @operation("number_pools_list")
    async def list(self, **params: Any) -> AsyncCursorPage[NumberPoolView]:
        """The org's number pools, newest first, with their member counts."""
        return await self._page(_number_pools_list(params))

    @operation("number_pools_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberPoolDetail:
        """Create a pool (Enterprise plan, else `403 FEATURE_NOT_IN_PLAN`), optionally with members: active
        voice numbers of the org on the platform account (`400 INVALID_INPUT` otherwise). `409 CONFLICT`
        for a name the org already uses.
        """
        return await self._call(_number_pools_create(body), idempotency_key, timeout)

    @operation("number_pools_get")
    async def get(self, pool_id: str, *, timeout: Timeout = None) -> NumberPoolDetail:
        """One pool with its members, their last use, and today's (UTC) call counts."""
        return await self._call(_number_pools_get(pool_id), timeout=timeout)

    @operation("number_pools_update")
    async def update(
        self, pool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberPoolDetail:
        """Change any subset of name, strategy, and per-number daily cap."""
        return await self._call(_number_pools_update(pool_id, body), idempotency_key, timeout)

    @operation("number_pools_delete")
    async def delete(self, pool_id: str, *, timeout: Timeout = None) -> NumberPoolDeleted:
        """Delete a pool (its numbers stay); `409 CONFLICT` with `details.batch_id` while a batch that has
        not finished dials from it.
        """
        return await self._call(_number_pools_delete(pool_id), timeout=timeout)

    @operation("number_pools_members_add")
    async def members_add(
        self, pool_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberPoolDetail:
        """Add active voice numbers of the org (platform account) to the pool; members already in it are
        kept as they are.
        """
        return await self._call(_number_pools_members_add(pool_id, body), idempotency_key, timeout)

    @operation("number_pools_members_delete")
    async def members_delete(
        self, pool_id: str, phone_number: str, *, timeout: Timeout = None
    ) -> NumberPoolDetail:
        """Remove a number from the pool; `404 NOT_FOUND` when it is not a member."""
        return await self._call(_number_pools_members_delete(pool_id, phone_number), timeout=timeout)


class InboundNumbers(SyncResource):
    """The org's numbers and their inbound and SMS configuration (blocking)."""

    @operation("inbound_list")
    def list(self, *, timeout: Timeout = None, **params: Any) -> InboundListResponse:
        """The org's numbers (pending, active, releasing), oldest first, with their configuration
        flattened.
        """
        return self._call(_inbound_list(params), timeout=timeout)

    @operation("inbound_insert")
    def insert(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundInsertResponse:
        """Import numbers the customer owns in a BYO Telnyx account: each is verified with the customer's
        key, moved to the account's Call Control App, and stored `active` at no platform price.
        """
        return self._call(_inbound_insert(body), idempotency_key, timeout)

    @operation("inbound_delete")
    def delete(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundDeleteResponse:
        """Detach one number of a BYO Telnyx account (its connection goes back to the original one). `404
        NOT_FOUND` unless it is a live number of that account, `409 CONFLICT` like a release.
        """
        return self._call(_inbound_delete(body), idempotency_key, timeout)

    @operation("inbound_get")
    def get(self, phone_number: str, *, timeout: Timeout = None) -> InboundNumberResponse:
        """One of the org's numbers with its configuration flattened; `404 NOT_FOUND` otherwise."""
        return self._call(_inbound_get(phone_number), timeout=timeout)

    @operation("inbound_update")
    def update(
        self, phone_number: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundUpdateResponse:
        """Merge a configuration update, validated like Send Call: `RUNNER_CONFLICT`, `INVALID_INPUT`,
        `VOICE_NOT_FOUND`, `TOOL_NOT_FOUND`, `PATHWAY_VERSION_NOT_FOUND`, `WEBHOOK_URL_REJECTED`; `409
        CONFLICT` while the number is being released.
        """
        return self._call(_inbound_update(phone_number, body), idempotency_key, timeout)

    @operation("inbound_release")
    def release(
        self, phone_number: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> InboundReleaseResponse:
        """Release a phone number: platform numbers are returned to the carrier, BYO numbers detached from
        the platform.
        """
        return self._call(_inbound_release(phone_number), idempotency_key, timeout)

    @operation("inbound_sms_get")
    def sms_get(self, phone_number: str, *, timeout: Timeout = None) -> InboundSmsResponse:
        """A number's SMS capability, the 10DLC / toll-free gate its replies face, and its SMS
        configuration with defaults; `404 NOT_FOUND` for a number the org does not hold.
        """
        return self._call(_inbound_sms_get(phone_number), timeout=timeout)

    @operation("inbound_sms_update")
    def sms_update(
        self, phone_number: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundSmsResponse:
        """Attach (`enabled: true`) or detach the number's SMS capability at the carrier and merge its SMS
        configuration.
        """
        return self._call(_inbound_sms_update(phone_number, body), idempotency_key, timeout)

    @operation("inbound_update_label")
    def update_label(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundLabelResponse:
        """Set or clear a number's label. `404 NOT_FOUND` for a number the org does not hold."""
        return self._call(_inbound_update_label(body), idempotency_key, timeout)

    @operation("inbound_update_label_v1")
    def update_label_v1(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundLabelResponse:
        """`POST /inbound/update_label` under `/v1`."""
        return self._call(_inbound_update_label_v1(body), idempotency_key, timeout)


class AsyncInboundNumbers(AsyncResource):
    """The org's numbers and their inbound and SMS configuration (asyncio)."""

    @operation("inbound_list")
    async def list(self, *, timeout: Timeout = None, **params: Any) -> InboundListResponse:
        """The org's numbers (pending, active, releasing), oldest first, with their configuration
        flattened.
        """
        return await self._call(_inbound_list(params), timeout=timeout)

    @operation("inbound_insert")
    async def insert(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundInsertResponse:
        """Import numbers the customer owns in a BYO Telnyx account: each is verified with the customer's
        key, moved to the account's Call Control App, and stored `active` at no platform price.
        """
        return await self._call(_inbound_insert(body), idempotency_key, timeout)

    @operation("inbound_delete")
    async def delete(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundDeleteResponse:
        """Detach one number of a BYO Telnyx account (its connection goes back to the original one). `404
        NOT_FOUND` unless it is a live number of that account, `409 CONFLICT` like a release.
        """
        return await self._call(_inbound_delete(body), idempotency_key, timeout)

    @operation("inbound_get")
    async def get(self, phone_number: str, *, timeout: Timeout = None) -> InboundNumberResponse:
        """One of the org's numbers with its configuration flattened; `404 NOT_FOUND` otherwise."""
        return await self._call(_inbound_get(phone_number), timeout=timeout)

    @operation("inbound_update")
    async def update(
        self, phone_number: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundUpdateResponse:
        """Merge a configuration update, validated like Send Call: `RUNNER_CONFLICT`, `INVALID_INPUT`,
        `VOICE_NOT_FOUND`, `TOOL_NOT_FOUND`, `PATHWAY_VERSION_NOT_FOUND`, `WEBHOOK_URL_REJECTED`; `409
        CONFLICT` while the number is being released.
        """
        return await self._call(_inbound_update(phone_number, body), idempotency_key, timeout)

    @operation("inbound_release")
    async def release(
        self, phone_number: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> InboundReleaseResponse:
        """Release a phone number: platform numbers are returned to the carrier, BYO numbers detached from
        the platform.
        """
        return await self._call(_inbound_release(phone_number), idempotency_key, timeout)

    @operation("inbound_sms_get")
    async def sms_get(self, phone_number: str, *, timeout: Timeout = None) -> InboundSmsResponse:
        """A number's SMS capability, the 10DLC / toll-free gate its replies face, and its SMS
        configuration with defaults; `404 NOT_FOUND` for a number the org does not hold.
        """
        return await self._call(_inbound_sms_get(phone_number), timeout=timeout)

    @operation("inbound_sms_update")
    async def sms_update(
        self, phone_number: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundSmsResponse:
        """Attach (`enabled: true`) or detach the number's SMS capability at the carrier and merge its SMS
        configuration.
        """
        return await self._call(_inbound_sms_update(phone_number, body), idempotency_key, timeout)

    @operation("inbound_update_label")
    async def update_label(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundLabelResponse:
        """Set or clear a number's label. `404 NOT_FOUND` for a number the org does not hold."""
        return await self._call(_inbound_update_label(body), idempotency_key, timeout)

    @operation("inbound_update_label_v1")
    async def update_label_v1(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> InboundLabelResponse:
        """`POST /inbound/update_label` under `/v1`."""
        return await self._call(_inbound_update_label_v1(body), idempotency_key, timeout)


class NumberSipTrunks(SyncResource):
    """SIP trunks to your own PBX or carrier (blocking)."""

    @operation("sip_trunks_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[SipTrunkView]:
        """The org's SIP trunks, newest first."""
        return self._call(_sip_trunks_list(), timeout=timeout)

    @operation("sip_trunks_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SipTrunkCreated:
        """Create a SIP trunk (Enterprise plan, else `403 FEATURE_NOT_IN_PLAN`). `credentials.password` is
        returned only in this answer. `502 CARRIER_ERROR` when the carrier refuses (nothing is kept).
        """
        return self._call(_sip_trunks_create(body), idempotency_key, timeout)

    @operation("sip_trunks_get")
    def get(self, trunk_id: str, *, timeout: Timeout = None) -> SipTrunkDetail:
        """One SIP trunk with its numbers."""
        return self._call(_sip_trunks_get(trunk_id), timeout=timeout)

    @operation("sip_trunks_update")
    def update(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SipTrunkDetail:
        """Rename a trunk or change where its outbound calls go (`outbound=None`: receive only)."""
        return self._call(_sip_trunks_update(trunk_id, body), idempotency_key, timeout)

    @operation("sip_trunks_delete")
    def delete(self, trunk_id: str, *, timeout: Timeout = None) -> SipTrunkDeleted:
        """Delete a trunk; its credentials stop working. `409 CONFLICT` while it has numbers or active
        calls.
        """
        return self._call(_sip_trunks_delete(trunk_id), timeout=timeout)

    @operation("sip_trunks_check")
    def check(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> SipTrunkCheckResult:
        """Check the trunk's setup without placing a call."""
        return self._call(_sip_trunks_check(trunk_id), idempotency_key, timeout)

    @operation("sip_trunks_numbers_add")
    def add_numbers(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SipTrunkNumbersAdded:
        """Add numbers you own to the trunk: confirmed by you (`ownership_confirmed`), or found in your
        Twilio account (`twilio`). Numbers that could not be added are in `failed`, not an HTTP error.
        """
        return self._call(_sip_trunks_numbers_add(trunk_id, body), idempotency_key, timeout)

    @operation("sip_trunks_rotate_password")
    def rotate_password(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> SipTrunkCredentials:
        """Replace the password your side authenticates with; the old one stops working at once. The new
        one is returned only in this answer.
        """
        return self._call(_sip_trunks_rotate_password(trunk_id), idempotency_key, timeout)

    @operation("sip_trunks_twilio_numbers")
    def twilio_numbers(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> builtins.list[TwilioNumberView]:
        """The numbers of your Twilio account, to choose which to add. The API key is not stored."""
        return self._call(_sip_trunks_twilio_numbers(trunk_id, body), idempotency_key, timeout)


class AsyncNumberSipTrunks(AsyncResource):
    """SIP trunks to your own PBX or carrier (asyncio)."""

    @operation("sip_trunks_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[SipTrunkView]:
        """The org's SIP trunks, newest first."""
        return await self._call(_sip_trunks_list(), timeout=timeout)

    @operation("sip_trunks_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SipTrunkCreated:
        """Create a SIP trunk (Enterprise plan, else `403 FEATURE_NOT_IN_PLAN`). `credentials.password` is
        returned only in this answer. `502 CARRIER_ERROR` when the carrier refuses (nothing is kept).
        """
        return await self._call(_sip_trunks_create(body), idempotency_key, timeout)

    @operation("sip_trunks_get")
    async def get(self, trunk_id: str, *, timeout: Timeout = None) -> SipTrunkDetail:
        """One SIP trunk with its numbers."""
        return await self._call(_sip_trunks_get(trunk_id), timeout=timeout)

    @operation("sip_trunks_update")
    async def update(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SipTrunkDetail:
        """Rename a trunk or change where its outbound calls go (`outbound=None`: receive only)."""
        return await self._call(_sip_trunks_update(trunk_id, body), idempotency_key, timeout)

    @operation("sip_trunks_delete")
    async def delete(self, trunk_id: str, *, timeout: Timeout = None) -> SipTrunkDeleted:
        """Delete a trunk; its credentials stop working. `409 CONFLICT` while it has numbers or active
        calls.
        """
        return await self._call(_sip_trunks_delete(trunk_id), timeout=timeout)

    @operation("sip_trunks_check")
    async def check(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> SipTrunkCheckResult:
        """Check the trunk's setup without placing a call."""
        return await self._call(_sip_trunks_check(trunk_id), idempotency_key, timeout)

    @operation("sip_trunks_numbers_add")
    async def add_numbers(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SipTrunkNumbersAdded:
        """Add numbers you own to the trunk: confirmed by you (`ownership_confirmed`), or found in your
        Twilio account (`twilio`). Numbers that could not be added are in `failed`, not an HTTP error.
        """
        return await self._call(_sip_trunks_numbers_add(trunk_id, body), idempotency_key, timeout)

    @operation("sip_trunks_rotate_password")
    async def rotate_password(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> SipTrunkCredentials:
        """Replace the password your side authenticates with; the old one stops working at once. The new
        one is returned only in this answer.
        """
        return await self._call(_sip_trunks_rotate_password(trunk_id), idempotency_key, timeout)

    @operation("sip_trunks_twilio_numbers")
    async def twilio_numbers(
        self, trunk_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> builtins.list[TwilioNumberView]:
        """The numbers of your Twilio account, to choose which to add. The API key is not stored."""
        return await self._call(_sip_trunks_twilio_numbers(trunk_id, body), idempotency_key, timeout)


class Numbers(SyncResource):
    """Phone numbers (blocking)."""

    @cached_property
    def pools(self) -> NumberPools:
        """``pools`` operations."""
        return NumberPools(self._client)

    @cached_property
    def inbound(self) -> InboundNumbers:
        """``inbound`` operations."""
        return InboundNumbers(self._client)

    @cached_property
    def sip_trunks(self) -> NumberSipTrunks:
        """``sip_trunks`` operations."""
        return NumberSipTrunks(self._client)

    @operation("numbers_available")
    def available(self, *, timeout: Timeout = None, **params: Any) -> AvailableNumbersResponse:
        """Purchasable numbers matching the filters with their monthly price; results are cached for 60 s.
        `404 NO_NUMBERS_FOUND` when nothing matches, `502 CARRIER_ERROR` when the carrier fails.
        """
        return self._call(_numbers_available(params), timeout=timeout)

    @operation("numbers_purchase")
    def purchase(
        self,
        *,
        encrypted_key: str | None = None,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> NumberPurchase:
        """Buy a phone number (exact `phone_number`, first of `area_code`, or any) and configure it with
        any InboundConfig field. `encrypted_key` buys in a BYO Telnyx account. A carrier order that is not
        complete yet answers 202, parsed as `NumberOrderPendingResponse`.
        """
        return self._call(_numbers_purchase(encrypted_key, body), idempotency_key, timeout)

    @operation("numbers_purchase_v1")
    def purchase_v1(
        self,
        *,
        encrypted_key: str | None = None,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> NumberPurchase:
        """`POST /numbers/purchase` under `/v1`. `encrypted_key` buys in a BYO Telnyx account; a pending
        carrier order (202) is a `NumberOrderPendingResponse`.
        """
        return self._call(_numbers_purchase_v1(encrypted_key, body), idempotency_key, timeout)


class AsyncNumbers(AsyncResource):
    """Phone numbers (asyncio)."""

    @cached_property
    def pools(self) -> AsyncNumberPools:
        """``pools`` operations."""
        return AsyncNumberPools(self._client)

    @cached_property
    def inbound(self) -> AsyncInboundNumbers:
        """``inbound`` operations."""
        return AsyncInboundNumbers(self._client)

    @cached_property
    def sip_trunks(self) -> AsyncNumberSipTrunks:
        """``sip_trunks`` operations."""
        return AsyncNumberSipTrunks(self._client)

    @operation("numbers_available")
    async def available(self, *, timeout: Timeout = None, **params: Any) -> AvailableNumbersResponse:
        """Purchasable numbers matching the filters with their monthly price; results are cached for 60 s.
        `404 NO_NUMBERS_FOUND` when nothing matches, `502 CARRIER_ERROR` when the carrier fails.
        """
        return await self._call(_numbers_available(params), timeout=timeout)

    @operation("numbers_purchase")
    async def purchase(
        self,
        *,
        encrypted_key: str | None = None,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> NumberPurchase:
        """Buy a phone number (exact `phone_number`, first of `area_code`, or any) and configure it with
        any InboundConfig field. `encrypted_key` buys in a BYO Telnyx account. A carrier order that is not
        complete yet answers 202, parsed as `NumberOrderPendingResponse`.
        """
        return await self._call(_numbers_purchase(encrypted_key, body), idempotency_key, timeout)

    @operation("numbers_purchase_v1")
    async def purchase_v1(
        self,
        *,
        encrypted_key: str | None = None,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> NumberPurchase:
        """`POST /numbers/purchase` under `/v1`. `encrypted_key` buys in a BYO Telnyx account; a pending
        carrier order (202) is a `NumberOrderPendingResponse`.
        """
        return await self._call(_numbers_purchase_v1(encrypted_key, body), idempotency_key, timeout)
