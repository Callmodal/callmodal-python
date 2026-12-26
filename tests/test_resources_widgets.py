"""``client.widgets`` (specs/26 §2.2; specs/18): management, threads and the visitor API's own headers."""

from __future__ import annotations

import json

import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, CallModal, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
ORIGIN = "https://shop.example"
API_KEY = "cm_test_sdk"  # the conftest clients' key
VISITOR = "wst_visitor_session"


@FLAVOURS
async def test_session_create_sends_the_origin(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/widget/v1/session").respond(200, json=example("widget_session_create"))

    session = await materialize(
        root(flavour, client, aclient).widgets.session_create(origin=ORIGIN, public_key="wgt_abc")
    )

    request = route.calls.last.request
    assert isinstance(session, models.WidgetSessionView)
    assert request.headers["Origin"] == ORIGIN
    assert json.loads(request.content) == {"public_key": "wgt_abc"}


@FLAVOURS
async def test_visitor_messages_use_the_session_token_not_the_api_key(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    create = api.post("/widget/v1/messages").respond(200, json=example("widget_message_create"))
    listing = api.get("/widget/v1/messages").respond(200, json=example("widget_messages_list"))
    widgets = root(flavour, client, aclient).widgets

    reply = await materialize(widgets.message_create(session_token=VISITOR, origin=ORIGIN, text="Hours?"))
    messages = await materialize(widgets.messages_list(session_token=VISITOR, origin=ORIGIN, after="m-1"))

    assert isinstance(reply, models.WidgetMessageView)
    assert isinstance(messages, models.WidgetMessagesView)
    for request in (create.calls.last.request, listing.calls.last.request):
        assert request.headers["Authorization"] == f"Bearer {VISITOR}"
        assert API_KEY not in request.headers["Authorization"]
        assert request.headers["Origin"] == ORIGIN
    assert json.loads(create.calls.last.request.content) == {"text": "Hours?"}
    assert dict(listing.calls.last.request.url.params) == {"after": "m-1"}


@FLAVOURS
async def test_management_calls_keep_the_api_key(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    rotate = api.post("/v1/widget/wg-1/rotate_key").respond(200, json=example("widgets_rotate_key"))
    embed = api.get("/v1/widget/wg-1/embed_code").respond(200, json=example("widgets_embed_code"))
    widgets = root(flavour, client, aclient).widgets

    rotated = await materialize(widgets.rotate_key("wg-1"))
    snippet = await materialize(widgets.embed_code("wg-1"))

    assert isinstance(rotated, models.WidgetView)
    assert isinstance(snippet, models.WidgetEmbedCode)
    assert rotate.calls.last.request.content == b""
    assert embed.calls.last.request.headers["Authorization"] == f"Bearer {API_KEY}"


@FLAVOURS
async def test_thread_message_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/widget/wg-1/threads/th-1/message").respond(
        200, json=example("widget_threads_message")
    )

    sent = await materialize(
        root(flavour, client, aclient).widgets.threads.message(
            "wg-1", "th-1", text="Hi, Ana here.", takeover=False
        )
    )

    assert isinstance(sent, models.WidgetThreadMessageView)
    assert json.loads(route.calls.last.request.content) == {"text": "Hi, Ana here.", "takeover": False}
