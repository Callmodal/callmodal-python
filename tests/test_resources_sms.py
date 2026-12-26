"""``client.sms`` (specs/26 §2.2; specs/17): sending, conversations, 10DLC and toll-free verification."""

from __future__ import annotations

import json

import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, AsyncCursorPage, CallModal, SyncCursorPage, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])


@FLAVOURS
async def test_send_keeps_api_field_names(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/sms/send").respond(200, json=example("sms_send"))

    sent = await materialize(
        root(flavour, client, aclient).sms.send(
            agent_number="+16282345678", user_number="+14155550123", message="Hi", idempotency_key="sms-1"
        )
    )

    request = route.calls.last.request
    assert isinstance(sent, models.SmsSendView)
    assert json.loads(request.content) == {
        "agent_number": "+16282345678",
        "user_number": "+14155550123",
        "message": "Hi",
    }
    assert request.headers["Idempotency-Key"] == "sms-1"


@FLAVOURS
async def test_conversation_messages_page_and_send(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    listing = api.get("/v1/sms/conversations/cv-1/messages").respond(
        200, json=example("sms_conversation_messages_list")
    )
    send = api.post("/v1/sms/conversations/cv-1/messages").respond(
        200, json=example("sms_conversation_messages_send")
    )
    conversations = root(flavour, client, aclient).sms.conversations

    page = await materialize(conversations.messages_list("cv-1", limit=20))
    sent = await materialize(conversations.messages_send("cv-1", message="A human here."))

    assert isinstance(page, SyncCursorPage | AsyncCursorPage)
    assert all(isinstance(item, models.MessageView) for item in page.data)
    assert dict(listing.calls.last.request.url.params) == {"limit": "20"}
    assert isinstance(sent, models.HumanMessageView)
    assert json.loads(send.calls.last.request.content) == {"message": "A human here."}


@FLAVOURS
async def test_brand_vetting_and_campaign_numbers(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    vetting = api.post("/v1/sms/10dlc/brands/br-1/vetting").respond(
        200, json=example("tendlc_brands_vetting")
    )
    numbers = api.post("/v1/sms/10dlc/campaigns/cp-1/numbers").respond(
        200, json=example("tendlc_campaigns_numbers")
    )
    sms = root(flavour, client, aclient).sms

    vetted = await materialize(sms.brands.vetting("br-1", vetting_class="STANDARD"))
    assigned = await materialize(sms.campaigns.numbers("cp-1", phone_numbers=["+16282345678"]))

    assert isinstance(vetted, models.VettingView)
    assert isinstance(assigned, models.NumberAssignView)
    assert json.loads(vetting.calls.last.request.content) == {"vetting_class": "STANDARD"}
    assert json.loads(numbers.calls.last.request.content) == {"phone_numbers": ["+16282345678"]}


@FLAVOURS
async def test_tollfree_verification_get_and_campaign_filter(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    get = api.get("/v1/sms/tollfree_verifications/tf-1").respond(
        200, json=example("tollfree_verifications_get")
    )
    campaigns = api.get("/v1/sms/10dlc/campaigns").respond(200, json=example("tendlc_campaigns_list"))
    sms = root(flavour, client, aclient).sms

    verification = await materialize(sms.tollfree_verifications.get("tf-1"))
    page = await materialize(sms.campaigns.list(brand_id="br-1"))

    assert isinstance(verification, models.TollfreeVerificationView)
    assert get.called
    assert all(isinstance(item, models.CampaignView) for item in page.data)
    assert dict(campaigns.calls.last.request.url.params) == {"brand_id": "br-1"}


@FLAVOURS
async def test_whatsapp_queries_consent_and_send(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    templates = api.get("/v1/sms/whatsapp/templates").respond(200, json=example("whatsapp_templates_list"))
    recipient = api.get("/v1/sms/whatsapp/recipient").respond(200, json=example("whatsapp_recipient_get"))
    consent = api.put("/v1/sms/whatsapp/consent").respond(200, json=example("whatsapp_consent_update"))
    send = api.post("/v1/sms/whatsapp/send").respond(200, json=example("whatsapp_send"))
    disconnect = api.delete("/v1/sms/whatsapp/senders/%2B16282345678").respond(
        200, json=example("whatsapp_senders_disconnect")
    )
    whatsapp = root(flavour, client, aclient).sms.whatsapp
    agent, user = "+16282345678", "+14155550123"

    listed = await materialize(whatsapp.list_templates(agent_number=agent))
    await materialize(whatsapp.get_recipient(agent_number=agent, user_number=user))
    await materialize(whatsapp.update_consent(user_number=user, status="opted_out"))
    sent = await materialize(whatsapp.send(agent_number=agent, user_number=user, text="Hi"))
    await materialize(whatsapp.disconnect_sender(agent))

    assert all(isinstance(item, models.WhatsAppTemplateView) for item in listed)
    assert isinstance(sent, models.SmsSendView)
    assert dict(templates.calls.last.request.url.params) == {"agent_number": agent}
    assert dict(recipient.calls.last.request.url.params) == {"agent_number": agent, "user_number": user}
    assert json.loads(consent.calls.last.request.content) == {"user_number": user, "status": "opted_out"}
    assert json.loads(send.calls.last.request.content) == {
        "agent_number": agent,
        "user_number": user,
        "text": "Hi",
    }
    assert disconnect.calls.last.request.url.raw_path == b"/v1/sms/whatsapp/senders/%2B16282345678"
