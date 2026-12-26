"""``client.billing``: credits, invoices, plans and subscriptions (specs/26 §2.2; specs/21).

Method names are the operationIds minus ``billing_``.
"""

from __future__ import annotations

import builtins
from typing import Any

from pydantic import TypeAdapter

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    AutoRechargeView,
    BalanceView,
    CheckoutView,
    CreditTransferView,
    InvoiceDetailView,
    InvoiceView,
    LedgerEntryView,
    LimitsView,
    PlanView,
    PortalView,
    SubscriptionView,
)

from ._base import (
    AsyncResource,
    PageReq,
    Req,
    SyncResource,
    Timeout,
    adapted,
    data,
    data_list,
    fields,
    location,
    optional_body,
    path,
)

_CHECKOUT_OR_SUBSCRIPTION: TypeAdapter[CheckoutView | SubscriptionView] = TypeAdapter(
    CheckoutView | SubscriptionView
)
_OPTIONAL_SUBSCRIPTION: TypeAdapter[SubscriptionView | None] = TypeAdapter(SubscriptionView | None)

__all__ = ["AsyncBilling", "Billing"]


def _billing_auto_recharge_update(values: dict[str, Any]) -> Req[AutoRechargeView]:
    return Req("PUT", "/v1/billing/auto_recharge", data(AutoRechargeView), json=fields(values))


def _billing_balance_get() -> Req[BalanceView]:
    return Req("GET", "/v1/billing/balance", data(BalanceView))


def _billing_invoices_list(params: dict[str, Any]) -> PageReq[InvoiceView]:
    return PageReq("/v1/billing/invoices", InvoiceView, fields(params))


def _billing_invoice_get(invoice_id: str) -> Req[InvoiceDetailView]:
    return Req(
        "GET", path("/v1/billing/invoices/{invoice_id}", invoice_id=invoice_id), data(InvoiceDetailView)
    )


def _billing_invoice_pdf(invoice_id: str) -> Req[str]:
    return Req(
        "GET", path("/v1/billing/invoices/{invoice_id}/pdf", invoice_id=invoice_id), location, redirect=True
    )


def _billing_ledger_list(params: dict[str, Any]) -> PageReq[LedgerEntryView]:
    return PageReq("/v1/billing/ledger", LedgerEntryView, fields(params))


def _billing_limits_get() -> Req[LimitsView]:
    return Req("GET", "/v1/billing/limits", data(LimitsView))


def _billing_plans_list() -> Req[builtins.list[PlanView]]:
    return Req("GET", "/v1/billing/plans", data_list(PlanView))


def _billing_portal_get(params: dict[str, Any]) -> Req[PortalView]:
    return Req("GET", "/v1/billing/portal", data(PortalView), params=fields(params))


def _billing_subscription_cancel(values: dict[str, Any]) -> Req[SubscriptionView]:
    return Req("DELETE", "/v1/billing/subscription", data(SubscriptionView), json=optional_body(values))


def _billing_subscription_get() -> Req[SubscriptionView | None]:
    return Req("GET", "/v1/billing/subscription", adapted(_OPTIONAL_SUBSCRIPTION))


def _billing_subscription_create(values: dict[str, Any]) -> Req[CheckoutView | SubscriptionView]:
    return Req("POST", "/v1/billing/subscription", adapted(_CHECKOUT_OR_SUBSCRIPTION), json=fields(values))


def _billing_topup_create(values: dict[str, Any]) -> Req[CheckoutView]:
    return Req("POST", "/v1/billing/topup", data(CheckoutView), json=fields(values))


def _billing_credit_transfer_create(values: dict[str, Any]) -> Req[CreditTransferView]:
    return Req("POST", "/v1/billing/transfer", data(CreditTransferView), json=fields(values))


class Billing(SyncResource):
    """Billing (blocking)."""

    @operation("billing_auto_recharge_update")
    def auto_recharge_update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AutoRechargeView:
        """Turn auto-recharge on or off and set its threshold and amount; enabling needs a saved payment
        method (`INVALID_INPUT` otherwise).
        """
        return self._call(_billing_auto_recharge_update(body), idempotency_key, timeout)

    @operation("billing_balance_get")
    def balance_get(self, *, timeout: Timeout = None) -> BalanceView:
        """The org's credit balance, open holds, available credit, credit limit, and auto-recharge
        settings.
        """
        return self._call(_billing_balance_get(), timeout=timeout)

    @operation("billing_invoices_list")
    def invoices_list(self, **params: Any) -> SyncCursorPage[InvoiceView]:
        """The org's monthly invoices and statements, newest first, with short-lived PDF links."""
        return self._page(_billing_invoices_list(params))

    @operation("billing_invoice_get")
    def invoice_get(self, invoice_id: str, *, timeout: Timeout = None) -> InvoiceDetailView:
        """One invoice with its subtotal, credits applied, line items, and a short-lived PDF link."""
        return self._call(_billing_invoice_get(invoice_id), timeout=timeout)

    @operation("billing_invoice_pdf")
    def invoice_pdf(self, invoice_id: str, *, timeout: Timeout = None) -> str:
        """The invoice PDF's presigned URL (valid 15 minutes), read from the redirect's ``Location``
        (never followed); ``NotFoundError`` until the PDF is rendered.
        """
        return self._call(_billing_invoice_pdf(invoice_id), timeout=timeout)

    @operation("billing_ledger_list")
    def ledger_list(self, **params: Any) -> SyncCursorPage[LedgerEntryView]:
        """The org's credit ledger entries, newest first, filtered by entry type and time window."""
        return self._page(_billing_ledger_list(params))

    @operation("billing_limits_get")
    def limits_get(self, *, timeout: Timeout = None) -> LimitsView:
        """The org's caps in force and its usage: calls today, this hour, active calls, international
        calls.
        """
        return self._call(_billing_limits_get(), timeout=timeout)

    @operation("billing_plans_list")
    def plans_list(self, *, timeout: Timeout = None) -> builtins.list[PlanView]:
        """The public plans with their prices, caps, and features; the org's plan has `current: true`."""
        return self._call(_billing_plans_list(), timeout=timeout)

    @operation("billing_portal_get")
    def portal_get(self, *, timeout: Timeout = None, **params: Any) -> PortalView:
        """A Stripe customer portal session to manage payment methods and see Stripe invoices."""
        return self._call(_billing_portal_get(params), timeout=timeout)

    @operation("billing_subscription_cancel")
    def subscription_cancel(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SubscriptionView:
        """Cancel the live subscription at the end of the paid period (default) or now (`at_period_end:
        false`, the org moves to `start`); `CONFLICT` without one.
        """
        return self._call(_billing_subscription_cancel(body), idempotency_key, timeout)

    @operation("billing_subscription_get")
    def subscription_get(self, *, timeout: Timeout = None) -> SubscriptionView | None:
        """The org's live plan subscription, or null when it has none."""
        return self._call(_billing_subscription_get(), timeout=timeout)

    @operation("billing_subscription_create")
    def subscription_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CheckoutView | SubscriptionView:
        """Subscribe to a plan (`{checkout_url}` when the org has no live subscription) or change the live
        one (the updated subscription; a downgrade keeps the current plan until the period renews).
        """
        return self._call(_billing_subscription_create(body), idempotency_key, timeout)

    @operation("billing_topup_create")
    def topup_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CheckoutView:
        """A Stripe Checkout page buying credits ($10 to $10 000, whole cents); the card is saved for
        auto-recharge and the credits post when Stripe confirms the payment.
        """
        return self._call(_billing_topup_create(body), idempotency_key, timeout)

    @operation("billing_credit_transfer_create")
    def credit_transfer_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CreditTransferView:
        """Move credits from this org to a direct sub-account (`to_child`, default) or back (`to_parent`)
        in one transaction; the sender's available balance must cover the amount
        (`INSUFFICIENT_CREDITS`).
        """
        return self._call(_billing_credit_transfer_create(body), idempotency_key, timeout)


class AsyncBilling(AsyncResource):
    """Billing (asyncio)."""

    @operation("billing_auto_recharge_update")
    async def auto_recharge_update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> AutoRechargeView:
        """Turn auto-recharge on or off and set its threshold and amount; enabling needs a saved payment
        method (`INVALID_INPUT` otherwise).
        """
        return await self._call(_billing_auto_recharge_update(body), idempotency_key, timeout)

    @operation("billing_balance_get")
    async def balance_get(self, *, timeout: Timeout = None) -> BalanceView:
        """The org's credit balance, open holds, available credit, credit limit, and auto-recharge
        settings.
        """
        return await self._call(_billing_balance_get(), timeout=timeout)

    @operation("billing_invoices_list")
    async def invoices_list(self, **params: Any) -> AsyncCursorPage[InvoiceView]:
        """The org's monthly invoices and statements, newest first, with short-lived PDF links."""
        return await self._page(_billing_invoices_list(params))

    @operation("billing_invoice_get")
    async def invoice_get(self, invoice_id: str, *, timeout: Timeout = None) -> InvoiceDetailView:
        """One invoice with its subtotal, credits applied, line items, and a short-lived PDF link."""
        return await self._call(_billing_invoice_get(invoice_id), timeout=timeout)

    @operation("billing_invoice_pdf")
    async def invoice_pdf(self, invoice_id: str, *, timeout: Timeout = None) -> str:
        """The invoice PDF's presigned URL (valid 15 minutes), read from the redirect's ``Location``
        (never followed); ``NotFoundError`` until the PDF is rendered.
        """
        return await self._call(_billing_invoice_pdf(invoice_id), timeout=timeout)

    @operation("billing_ledger_list")
    async def ledger_list(self, **params: Any) -> AsyncCursorPage[LedgerEntryView]:
        """The org's credit ledger entries, newest first, filtered by entry type and time window."""
        return await self._page(_billing_ledger_list(params))

    @operation("billing_limits_get")
    async def limits_get(self, *, timeout: Timeout = None) -> LimitsView:
        """The org's caps in force and its usage: calls today, this hour, active calls, international
        calls.
        """
        return await self._call(_billing_limits_get(), timeout=timeout)

    @operation("billing_plans_list")
    async def plans_list(self, *, timeout: Timeout = None) -> builtins.list[PlanView]:
        """The public plans with their prices, caps, and features; the org's plan has `current: true`."""
        return await self._call(_billing_plans_list(), timeout=timeout)

    @operation("billing_portal_get")
    async def portal_get(self, *, timeout: Timeout = None, **params: Any) -> PortalView:
        """A Stripe customer portal session to manage payment methods and see Stripe invoices."""
        return await self._call(_billing_portal_get(params), timeout=timeout)

    @operation("billing_subscription_cancel")
    async def subscription_cancel(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SubscriptionView:
        """Cancel the live subscription at the end of the paid period (default) or now (`at_period_end:
        false`, the org moves to `start`); `CONFLICT` without one.
        """
        return await self._call(_billing_subscription_cancel(body), idempotency_key, timeout)

    @operation("billing_subscription_get")
    async def subscription_get(self, *, timeout: Timeout = None) -> SubscriptionView | None:
        """The org's live plan subscription, or null when it has none."""
        return await self._call(_billing_subscription_get(), timeout=timeout)

    @operation("billing_subscription_create")
    async def subscription_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CheckoutView | SubscriptionView:
        """Subscribe to a plan (`{checkout_url}` when the org has no live subscription) or change the live
        one (the updated subscription; a downgrade keeps the current plan until the period renews).
        """
        return await self._call(_billing_subscription_create(body), idempotency_key, timeout)

    @operation("billing_topup_create")
    async def topup_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CheckoutView:
        """A Stripe Checkout page buying credits ($10 to $10 000, whole cents); the card is saved for
        auto-recharge and the credits post when Stripe confirms the payment.
        """
        return await self._call(_billing_topup_create(body), idempotency_key, timeout)

    @operation("billing_credit_transfer_create")
    async def credit_transfer_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CreditTransferView:
        """Move credits from this org to a direct sub-account (`to_child`, default) or back (`to_parent`)
        in one transaction; the sender's available balance must cover the amount
        (`INSUFFICIENT_CREDITS`).
        """
        return await self._call(_billing_credit_transfer_create(body), idempotency_key, timeout)
