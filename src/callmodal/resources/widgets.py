"""``client.widgets``: web chat and voice widgets, their threads, and the visitor API (specs/26 §2.2;
specs/22).
"""

from __future__ import annotations

from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    WidgetDeleted,
    WidgetEmbedCode,
    WidgetIdentitySecret,
    WidgetMessagesView,
    WidgetMessageView,
    WidgetSessionView,
    WidgetThreadDetailView,
    WidgetThreadMessageView,
    WidgetThreadStatusView,
    WidgetThreadView,
    WidgetView,
)

from ._base import (
    AsyncResource,
    PageReq,
    Req,
    SyncResource,
    Timeout,
    data,
    fields,
    model,
    path,
    visitor_headers,
)

__all__ = ["AsyncWidgetThreads", "AsyncWidgets", "WidgetThreads", "Widgets"]


def _widget_threads_list(widget_id: str, params: dict[str, Any]) -> PageReq[WidgetThreadView]:
    return PageReq(
        path("/v1/widget/{widget_id}/threads", widget_id=widget_id), WidgetThreadView, fields(params)
    )


def _widget_threads_get(widget_id: str, thread_id: str) -> Req[WidgetThreadDetailView]:
    return Req(
        "GET",
        path("/v1/widget/{widget_id}/threads/{thread_id}", widget_id=widget_id, thread_id=thread_id),
        data(WidgetThreadDetailView),
    )


def _widget_threads_close(widget_id: str, thread_id: str) -> Req[WidgetThreadStatusView]:
    return Req(
        "POST",
        path("/v1/widget/{widget_id}/threads/{thread_id}/close", widget_id=widget_id, thread_id=thread_id),
        data(WidgetThreadStatusView),
    )


def _widget_threads_message(
    widget_id: str, thread_id: str, values: dict[str, Any]
) -> Req[WidgetThreadMessageView]:
    return Req(
        "POST",
        path("/v1/widget/{widget_id}/threads/{thread_id}/message", widget_id=widget_id, thread_id=thread_id),
        data(WidgetThreadMessageView),
        json=fields(values),
    )


def _widget_threads_release(widget_id: str, thread_id: str) -> Req[WidgetThreadStatusView]:
    return Req(
        "POST",
        path("/v1/widget/{widget_id}/threads/{thread_id}/release", widget_id=widget_id, thread_id=thread_id),
        data(WidgetThreadStatusView),
    )


def _widgets_list(params: dict[str, Any]) -> PageReq[WidgetView]:
    return PageReq("/v1/widget", WidgetView, fields(params))


def _widgets_create(values: dict[str, Any]) -> Req[WidgetView]:
    return Req("POST", "/v1/widget", data(WidgetView), json=fields(values))


def _widgets_get(widget_id: str) -> Req[WidgetView]:
    return Req("GET", path("/v1/widget/{widget_id}", widget_id=widget_id), data(WidgetView))


def _widgets_update(widget_id: str, values: dict[str, Any]) -> Req[WidgetView]:
    return Req(
        "PATCH", path("/v1/widget/{widget_id}", widget_id=widget_id), data(WidgetView), json=fields(values)
    )


def _widgets_delete(widget_id: str) -> Req[WidgetDeleted]:
    return Req("DELETE", path("/v1/widget/{widget_id}", widget_id=widget_id), data(WidgetDeleted))


def _widgets_embed_code(widget_id: str) -> Req[WidgetEmbedCode]:
    return Req("GET", path("/v1/widget/{widget_id}/embed_code", widget_id=widget_id), data(WidgetEmbedCode))


def _widgets_rotate_identity_secret(widget_id: str) -> Req[WidgetIdentitySecret]:
    return Req(
        "POST",
        path("/v1/widget/{widget_id}/rotate_identity_secret", widget_id=widget_id),
        data(WidgetIdentitySecret),
    )


def _widgets_rotate_key(widget_id: str) -> Req[WidgetView]:
    return Req("POST", path("/v1/widget/{widget_id}/rotate_key", widget_id=widget_id), data(WidgetView))


def _widget_session_create(origin: str, values: dict[str, Any]) -> Req[WidgetSessionView]:
    return Req(
        "POST",
        "/widget/v1/session",
        model(WidgetSessionView),
        json=fields(values),
        headers={"Origin": origin},
    )


def _widget_messages_list(session_token: str, origin: str, params: dict[str, Any]) -> Req[WidgetMessagesView]:
    return Req(
        "GET",
        "/widget/v1/messages",
        model(WidgetMessagesView),
        params=fields(params),
        headers=visitor_headers(session_token, origin),
    )


def _widget_message_create(session_token: str, origin: str, values: dict[str, Any]) -> Req[WidgetMessageView]:
    return Req(
        "POST",
        "/widget/v1/messages",
        model(WidgetMessageView),
        json=fields(values),
        headers=visitor_headers(session_token, origin),
    )


class WidgetThreads(SyncResource):
    """Visitor threads of a widget (blocking)."""

    @operation("widget_threads_list")
    def list(self, widget_id: str, **params: Any) -> SyncCursorPage[WidgetThreadView]:
        """The widget's threads, newest first, without their messages."""
        return self._page(_widget_threads_list(widget_id, params))

    @operation("widget_threads_get")
    def get(self, widget_id: str, thread_id: str, *, timeout: Timeout = None) -> WidgetThreadDetailView:
        """One thread of the widget with all its messages, oldest first."""
        return self._call(_widget_threads_get(widget_id, thread_id), timeout=timeout)

    @operation("widget_threads_close")
    def close(
        self, widget_id: str, thread_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetThreadStatusView:
        """Close the thread; the summary, disposition and `conversation.closed` follow like an SMS close. A
        closed thread is `409 CONFLICT`.
        """
        return self._call(_widget_threads_close(widget_id, thread_id), idempotency_key, timeout)

    @operation("widget_threads_message")
    def message(
        self,
        widget_id: str,
        thread_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> WidgetThreadMessageView:
        """Send a live-agent message to the visitor. With `takeover` (default) an active thread turns
        `human_takeover` and the AI stays silent until `release`. A closed thread is `409 CONFLICT`.
        """
        return self._call(_widget_threads_message(widget_id, thread_id, body), idempotency_key, timeout)

    @operation("widget_threads_release")
    def release(
        self, widget_id: str, thread_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetThreadStatusView:
        """End the human takeover; the AI answers the visitor again. A closed thread is `409 CONFLICT`."""
        return self._call(_widget_threads_release(widget_id, thread_id), idempotency_key, timeout)


class AsyncWidgetThreads(AsyncResource):
    """Visitor threads of a widget (asyncio)."""

    @operation("widget_threads_list")
    async def list(self, widget_id: str, **params: Any) -> AsyncCursorPage[WidgetThreadView]:
        """The widget's threads, newest first, without their messages."""
        return await self._page(_widget_threads_list(widget_id, params))

    @operation("widget_threads_get")
    async def get(self, widget_id: str, thread_id: str, *, timeout: Timeout = None) -> WidgetThreadDetailView:
        """One thread of the widget with all its messages, oldest first."""
        return await self._call(_widget_threads_get(widget_id, thread_id), timeout=timeout)

    @operation("widget_threads_close")
    async def close(
        self, widget_id: str, thread_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetThreadStatusView:
        """Close the thread; the summary, disposition and `conversation.closed` follow like an SMS close. A
        closed thread is `409 CONFLICT`.
        """
        return await self._call(_widget_threads_close(widget_id, thread_id), idempotency_key, timeout)

    @operation("widget_threads_message")
    async def message(
        self,
        widget_id: str,
        thread_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> WidgetThreadMessageView:
        """Send a live-agent message to the visitor. With `takeover` (default) an active thread turns
        `human_takeover` and the AI stays silent until `release`. A closed thread is `409 CONFLICT`.
        """
        return await self._call(_widget_threads_message(widget_id, thread_id, body), idempotency_key, timeout)

    @operation("widget_threads_release")
    async def release(
        self, widget_id: str, thread_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetThreadStatusView:
        """End the human takeover; the AI answers the visitor again. A closed thread is `409 CONFLICT`."""
        return await self._call(_widget_threads_release(widget_id, thread_id), idempotency_key, timeout)


class Widgets(SyncResource):
    """Widgets (blocking)."""

    @cached_property
    def threads(self) -> WidgetThreads:
        """``threads`` operations."""
        return WidgetThreads(self._client)

    @operation("widgets_list")
    def list(self, **params: Any) -> SyncCursorPage[WidgetView]:
        """The org's widgets, newest first."""
        return self._page(_widgets_list(params))

    @operation("widgets_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WidgetView:
        """Create a widget with a new `wgt_` public key."""
        return self._call(_widgets_create(body), idempotency_key, timeout)

    @operation("widgets_get")
    def get(self, widget_id: str, *, timeout: Timeout = None) -> WidgetView:
        """One widget."""
        return self._call(_widgets_get(widget_id), timeout=timeout)

    @operation("widgets_update")
    def update(
        self, widget_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WidgetView:
        """Change the sent fields; a sent `config` replaces the stored config whole."""
        return self._call(_widgets_update(widget_id, body), idempotency_key, timeout)

    @operation("widgets_delete")
    def delete(self, widget_id: str, *, timeout: Timeout = None) -> WidgetDeleted:
        """Soft-delete a widget; its embed script stops working."""
        return self._call(_widgets_delete(widget_id), timeout=timeout)

    @operation("widgets_embed_code")
    def embed_code(self, widget_id: str, *, timeout: Timeout = None) -> WidgetEmbedCode:
        """The HTML script tag snippet of the widget with the Subresource Integrity hash of the served
        script.
        """
        return self._call(_widgets_embed_code(widget_id), timeout=timeout)

    @operation("widgets_rotate_identity_secret")
    def rotate_identity_secret(
        self, widget_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetIdentitySecret:
        """Create a new identity secret for signing visitor `user_token` JWTs; it is shown only in this
        response and replaces the previous one.
        """
        return self._call(_widgets_rotate_identity_secret(widget_id), idempotency_key, timeout)

    @operation("widgets_rotate_key")
    def rotate_key(
        self, widget_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetView:
        """Give the widget a new `public_key`; the old key keeps working for 24 hours and open visitor
        sessions are revoked.
        """
        return self._call(_widgets_rotate_key(widget_id), idempotency_key, timeout)

    @operation("widget_session_create")
    def session_create(
        self, *, origin: str, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WidgetSessionView:
        """Start a visitor session for the widget of `public_key` from an allowed `Origin`. Sends `origin`
        as the `Origin` header.
        """
        return self._call(_widget_session_create(origin, body), idempotency_key, timeout)

    @operation("widget_messages_list")
    def messages_list(
        self, *, session_token: str, origin: str, timeout: Timeout = None, **params: Any
    ) -> WidgetMessagesView:
        """Long-poll (up to 25 s) for live-agent messages of the visitor's thread after `after`.
        Authenticated by the visitor's `session_token` (sent as the bearer) and `origin`.
        """
        return self._call(_widget_messages_list(session_token, origin, params), timeout=timeout)

    @operation("widget_message_create")
    def message_create(
        self,
        *,
        session_token: str,
        origin: str,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> WidgetMessageView:
        """Send a visitor message over HTTPS (when the socket is blocked) and get the AI reply, not
        streamed. Authenticated by the visitor's `session_token` (sent as the bearer) and `origin`.
        """
        return self._call(_widget_message_create(session_token, origin, body), idempotency_key, timeout)


class AsyncWidgets(AsyncResource):
    """Widgets (asyncio)."""

    @cached_property
    def threads(self) -> AsyncWidgetThreads:
        """``threads`` operations."""
        return AsyncWidgetThreads(self._client)

    @operation("widgets_list")
    async def list(self, **params: Any) -> AsyncCursorPage[WidgetView]:
        """The org's widgets, newest first."""
        return await self._page(_widgets_list(params))

    @operation("widgets_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WidgetView:
        """Create a widget with a new `wgt_` public key."""
        return await self._call(_widgets_create(body), idempotency_key, timeout)

    @operation("widgets_get")
    async def get(self, widget_id: str, *, timeout: Timeout = None) -> WidgetView:
        """One widget."""
        return await self._call(_widgets_get(widget_id), timeout=timeout)

    @operation("widgets_update")
    async def update(
        self, widget_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WidgetView:
        """Change the sent fields; a sent `config` replaces the stored config whole."""
        return await self._call(_widgets_update(widget_id, body), idempotency_key, timeout)

    @operation("widgets_delete")
    async def delete(self, widget_id: str, *, timeout: Timeout = None) -> WidgetDeleted:
        """Soft-delete a widget; its embed script stops working."""
        return await self._call(_widgets_delete(widget_id), timeout=timeout)

    @operation("widgets_embed_code")
    async def embed_code(self, widget_id: str, *, timeout: Timeout = None) -> WidgetEmbedCode:
        """The HTML script tag snippet of the widget with the Subresource Integrity hash of the served
        script.
        """
        return await self._call(_widgets_embed_code(widget_id), timeout=timeout)

    @operation("widgets_rotate_identity_secret")
    async def rotate_identity_secret(
        self, widget_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetIdentitySecret:
        """Create a new identity secret for signing visitor `user_token` JWTs; it is shown only in this
        response and replaces the previous one.
        """
        return await self._call(_widgets_rotate_identity_secret(widget_id), idempotency_key, timeout)

    @operation("widgets_rotate_key")
    async def rotate_key(
        self, widget_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> WidgetView:
        """Give the widget a new `public_key`; the old key keeps working for 24 hours and open visitor
        sessions are revoked.
        """
        return await self._call(_widgets_rotate_key(widget_id), idempotency_key, timeout)

    @operation("widget_session_create")
    async def session_create(
        self, *, origin: str, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WidgetSessionView:
        """Start a visitor session for the widget of `public_key` from an allowed `Origin`. Sends `origin`
        as the `Origin` header.
        """
        return await self._call(_widget_session_create(origin, body), idempotency_key, timeout)

    @operation("widget_messages_list")
    async def messages_list(
        self, *, session_token: str, origin: str, timeout: Timeout = None, **params: Any
    ) -> WidgetMessagesView:
        """Long-poll (up to 25 s) for live-agent messages of the visitor's thread after `after`.
        Authenticated by the visitor's `session_token` (sent as the bearer) and `origin`.
        """
        return await self._call(_widget_messages_list(session_token, origin, params), timeout=timeout)

    @operation("widget_message_create")
    async def message_create(
        self,
        *,
        session_token: str,
        origin: str,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> WidgetMessageView:
        """Send a visitor message over HTTPS (when the socket is blocked) and get the AI reply, not
        streamed. Authenticated by the visitor's `session_token` (sent as the bearer) and `origin`.
        """
        return await self._call(_widget_message_create(session_token, origin, body), idempotency_key, timeout)
