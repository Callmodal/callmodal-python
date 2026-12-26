"""``client.webhooks``: webhook endpoints, deliveries, signing secret and the org event stream (specs/26
§2.2; specs/19).

The signature helpers live in the top-level :mod:`callmodal.webhooks` module, not here.
"""

from __future__ import annotations

import builtins
from collections.abc import Sequence
from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal._streaming import AsyncOrgEventStream, OrgEventStream
from callmodal.models import (
    CliSigningSecret,
    RotatedSigningSecret,
    SigningSecretView,
    WebhookDeliveryDetail,
    WebhookDeliveryView,
    WebhookEndpointDeleted,
    WebhookEndpointView,
    WebhookEventType,
    WebhookTestResult,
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
    optional_body,
    path,
)

__all__ = [
    "AsyncWebhookDeliveries",
    "AsyncWebhookEndpoints",
    "AsyncWebhooks",
    "WebhookDeliveries",
    "WebhookEndpoints",
    "Webhooks",
]


def _webhooks_event_types_list() -> Req[builtins.list[WebhookEventType]]:
    return Req("GET", "/v1/webhooks/event-types", data_list(WebhookEventType))


def _webhooks_signing_secret_get() -> Req[SigningSecretView]:
    return Req("GET", "/v1/webhooks/signing-secret", data(SigningSecretView))


def _webhooks_cli_secret_get() -> Req[CliSigningSecret]:
    return Req("GET", "/v1/webhooks/cli-secret", data(CliSigningSecret))


def _webhooks_signing_secret_rotate() -> Req[RotatedSigningSecret]:
    return Req("POST", "/v1/webhooks/signing-secret/rotate", data(RotatedSigningSecret))


def _webhooks_endpoints_list() -> Req[builtins.list[WebhookEndpointView]]:
    return Req("GET", "/v1/webhooks/endpoints", data_list(WebhookEndpointView))


def _webhooks_endpoints_create(values: dict[str, Any]) -> Req[WebhookEndpointView]:
    return Req("POST", "/v1/webhooks/endpoints", data(WebhookEndpointView), json=fields(values))


def _webhooks_endpoints_delete(endpoint_id: str) -> Req[WebhookEndpointDeleted]:
    return Req(
        "DELETE",
        path("/v1/webhooks/endpoints/{endpoint_id}", endpoint_id=endpoint_id),
        data(WebhookEndpointDeleted),
    )


def _webhooks_endpoints_update(endpoint_id: str, values: dict[str, Any]) -> Req[WebhookEndpointView]:
    return Req(
        "PATCH",
        path("/v1/webhooks/endpoints/{endpoint_id}", endpoint_id=endpoint_id),
        data(WebhookEndpointView),
        json=fields(values),
    )


def _webhooks_endpoints_test(endpoint_id: str, values: dict[str, Any]) -> Req[WebhookTestResult]:
    return Req(
        "POST",
        path("/v1/webhooks/endpoints/{endpoint_id}/test", endpoint_id=endpoint_id),
        data(WebhookTestResult),
        json=optional_body(values),
    )


def _webhooks_deliveries_list(params: dict[str, Any]) -> PageReq[WebhookDeliveryView]:
    return PageReq("/v1/webhooks/deliveries", WebhookDeliveryView, fields(params))


def _webhooks_deliveries_get(delivery_id: str) -> Req[WebhookDeliveryDetail]:
    return Req(
        "GET",
        path("/v1/webhooks/deliveries/{delivery_id}", delivery_id=delivery_id),
        data(WebhookDeliveryDetail),
    )


def _webhooks_deliveries_replay(delivery_id: str) -> Req[WebhookDeliveryView]:
    return Req(
        "POST",
        path("/v1/webhooks/deliveries/{delivery_id}/replay", delivery_id=delivery_id),
        data(WebhookDeliveryView),
    )


_EVENTS_PATH = "/v1/events/stream"


def _events_params(types: str | Sequence[str] | None) -> dict[str, Any]:
    """``types`` as the comma-separated globs the API reads (``call.*,sms.received``)."""
    if types is None:
        return {}
    return {"types": types if isinstance(types, str) else ",".join(types)}


class WebhookEndpoints(SyncResource):
    """Webhook endpoints (blocking)."""

    @operation("webhooks_endpoints_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[WebhookEndpointView]:
        """Every webhook endpoint of the org, oldest first."""
        return self._call(_webhooks_endpoints_list(), timeout=timeout)

    @operation("webhooks_endpoints_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WebhookEndpointView:
        """Add an endpoint that receives the org's events (envelope format, specs/19 §7)."""
        return self._call(_webhooks_endpoints_create(body), idempotency_key, timeout)

    @operation("webhooks_endpoints_delete")
    def delete(self, endpoint_id: str, *, timeout: Timeout = None) -> WebhookEndpointDeleted:
        """Delete an endpoint; its pending deliveries are cancelled (`dead`, `endpoint_deleted`)."""
        return self._call(_webhooks_endpoints_delete(endpoint_id), timeout=timeout)

    @operation("webhooks_endpoints_update")
    def update(
        self, endpoint_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WebhookEndpointView:
        """Change any subset of an endpoint's fields; queued deliveries keep the URL they were created
        for.
        """
        return self._call(_webhooks_endpoints_update(endpoint_id, body), idempotency_key, timeout)

    @operation("webhooks_endpoints_test")
    def test(
        self, endpoint_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WebhookTestResult:
        """Send one synthetic signed event to the endpoint (also when disabled) and report what happened."""
        return self._call(_webhooks_endpoints_test(endpoint_id, body), idempotency_key, timeout)


class AsyncWebhookEndpoints(AsyncResource):
    """Webhook endpoints (asyncio)."""

    @operation("webhooks_endpoints_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[WebhookEndpointView]:
        """Every webhook endpoint of the org, oldest first."""
        return await self._call(_webhooks_endpoints_list(), timeout=timeout)

    @operation("webhooks_endpoints_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WebhookEndpointView:
        """Add an endpoint that receives the org's events (envelope format, specs/19 §7)."""
        return await self._call(_webhooks_endpoints_create(body), idempotency_key, timeout)

    @operation("webhooks_endpoints_delete")
    async def delete(self, endpoint_id: str, *, timeout: Timeout = None) -> WebhookEndpointDeleted:
        """Delete an endpoint; its pending deliveries are cancelled (`dead`, `endpoint_deleted`)."""
        return await self._call(_webhooks_endpoints_delete(endpoint_id), timeout=timeout)

    @operation("webhooks_endpoints_update")
    async def update(
        self, endpoint_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WebhookEndpointView:
        """Change any subset of an endpoint's fields; queued deliveries keep the URL they were created
        for.
        """
        return await self._call(_webhooks_endpoints_update(endpoint_id, body), idempotency_key, timeout)

    @operation("webhooks_endpoints_test")
    async def test(
        self, endpoint_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WebhookTestResult:
        """Send one synthetic signed event to the endpoint (also when disabled) and report what happened."""
        return await self._call(_webhooks_endpoints_test(endpoint_id, body), idempotency_key, timeout)


class WebhookDeliveries(SyncResource):
    """Webhook deliveries (blocking)."""

    @operation("webhooks_deliveries_list")
    def list(self, **params: Any) -> SyncCursorPage[WebhookDeliveryView]:
        """The org's webhook deliveries (per-call webhooks and endpoints), newest first, without payloads."""
        return self._page(_webhooks_deliveries_list(params))

    @operation("webhooks_deliveries_get")
    def get(self, delivery_id: str, *, timeout: Timeout = None) -> WebhookDeliveryDetail:
        """One delivery with its payload, request headers, last response excerpt, and attempt history."""
        return self._call(_webhooks_deliveries_get(delivery_id), timeout=timeout)

    @operation("webhooks_deliveries_replay")
    def replay(self, delivery_id: str, *, timeout: Timeout = None) -> WebhookDeliveryView:
        """Queue a finished delivery again: a new attempt series with the same event id, URL, and payload."""
        return self._call(_webhooks_deliveries_replay(delivery_id), timeout=timeout)


class AsyncWebhookDeliveries(AsyncResource):
    """Webhook deliveries (asyncio)."""

    @operation("webhooks_deliveries_list")
    async def list(self, **params: Any) -> AsyncCursorPage[WebhookDeliveryView]:
        """The org's webhook deliveries (per-call webhooks and endpoints), newest first, without payloads."""
        return await self._page(_webhooks_deliveries_list(params))

    @operation("webhooks_deliveries_get")
    async def get(self, delivery_id: str, *, timeout: Timeout = None) -> WebhookDeliveryDetail:
        """One delivery with its payload, request headers, last response excerpt, and attempt history."""
        return await self._call(_webhooks_deliveries_get(delivery_id), timeout=timeout)

    @operation("webhooks_deliveries_replay")
    async def replay(self, delivery_id: str, *, timeout: Timeout = None) -> WebhookDeliveryView:
        """Queue a finished delivery again: a new attempt series with the same event id, URL, and payload."""
        return await self._call(_webhooks_deliveries_replay(delivery_id), timeout=timeout)


class Webhooks(SyncResource):
    """Webhooks (blocking)."""

    @cached_property
    def endpoints(self) -> WebhookEndpoints:
        """Webhook endpoints."""
        return WebhookEndpoints(self._client)

    @cached_property
    def deliveries(self) -> WebhookDeliveries:
        """Webhook deliveries."""
        return WebhookDeliveries(self._client)

    @operation("webhooks_event_types_list")
    def event_types_list(self, *, timeout: Timeout = None) -> builtins.list[WebhookEventType]:
        """Every event type an endpoint can subscribe to (specs/19 §2), in catalog order."""
        return self._call(_webhooks_event_types_list(), timeout=timeout)

    @operation("webhooks_signing_secret_get")
    def signing_secret_get(self, *, timeout: Timeout = None) -> SigningSecretView:
        """The current secret's last four characters and issue time, plus the previous one's while it
        signs.
        """
        return self._call(_webhooks_signing_secret_get(), timeout=timeout)

    @operation("webhooks_signing_secret_rotate")
    def signing_secret_rotate(self, *, timeout: Timeout = None) -> RotatedSigningSecret:
        """Issue a new signing secret, returned only here; the old one keeps signing (second `v1=`) for 24
        h.
        """
        return self._call(_webhooks_signing_secret_rotate(), timeout=timeout)

    @operation("webhooks_cli_secret_get")
    def cli_secret_get(self, *, timeout: Timeout = None) -> CliSigningSecret:
        """The caller's `cm webhooks listen` signing secret (`whsec_cli_...`), derived from the org secret;
        changes when the org secret is rotated.
        """
        return self._call(_webhooks_cli_secret_get(), timeout=timeout)

    @operation("events_stream")
    def events(
        self, *, types: str | Sequence[str] | None = None, last_event_id: str | None = None
    ) -> OrgEventStream:
        """The org's new events as they happen (Server-Sent Events), filtered by ``types`` (event type globs,
        a list or a comma-separated string; default every type); resumes with ``Last-Event-ID`` after a drop.
        """
        stream = self._client.stream_events(
            _EVENTS_PATH, params=_events_params(types), last_event_id=last_event_id
        )
        return OrgEventStream(stream)


class AsyncWebhooks(AsyncResource):
    """Webhooks (asyncio)."""

    @cached_property
    def endpoints(self) -> AsyncWebhookEndpoints:
        """Webhook endpoints."""
        return AsyncWebhookEndpoints(self._client)

    @cached_property
    def deliveries(self) -> AsyncWebhookDeliveries:
        """Webhook deliveries."""
        return AsyncWebhookDeliveries(self._client)

    @operation("webhooks_event_types_list")
    async def event_types_list(self, *, timeout: Timeout = None) -> builtins.list[WebhookEventType]:
        """Every event type an endpoint can subscribe to (specs/19 §2), in catalog order."""
        return await self._call(_webhooks_event_types_list(), timeout=timeout)

    @operation("webhooks_signing_secret_get")
    async def signing_secret_get(self, *, timeout: Timeout = None) -> SigningSecretView:
        """The current secret's last four characters and issue time, plus the previous one's while it
        signs.
        """
        return await self._call(_webhooks_signing_secret_get(), timeout=timeout)

    @operation("webhooks_signing_secret_rotate")
    async def signing_secret_rotate(self, *, timeout: Timeout = None) -> RotatedSigningSecret:
        """Issue a new signing secret, returned only here; the old one keeps signing (second `v1=`) for 24
        h.
        """
        return await self._call(_webhooks_signing_secret_rotate(), timeout=timeout)

    @operation("webhooks_cli_secret_get")
    async def cli_secret_get(self, *, timeout: Timeout = None) -> CliSigningSecret:
        """The caller's `cm webhooks listen` signing secret (`whsec_cli_...`), derived from the org secret;
        changes when the org secret is rotated.
        """
        return await self._call(_webhooks_cli_secret_get(), timeout=timeout)

    @operation("events_stream", flavour="async")
    def events(
        self, *, types: str | Sequence[str] | None = None, last_event_id: str | None = None
    ) -> AsyncOrgEventStream:
        """The org's new events as they happen (Server-Sent Events), filtered by ``types`` (event type globs,
        a list or a comma-separated string; default every type); resumes with ``Last-Event-ID`` after a drop.
        """
        stream = self._client.stream_events(
            _EVENTS_PATH, params=_events_params(types), last_event_id=last_event_id
        )
        return AsyncOrgEventStream(stream)
