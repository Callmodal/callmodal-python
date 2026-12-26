"""``client.sms``: SMS conversations, 10DLC registration, toll-free verification and WhatsApp
(specs/26 §2.2; specs/21).
"""

from __future__ import annotations

from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    BrandView,
    CampaignView,
    ConversationCloseView,
    ConversationDeleted,
    ConversationDetailView,
    ConversationTakeoverView,
    ConversationView,
    HumanMessageView,
    MessageView,
    NumberAssignView,
    SmsNumberView,
    SmsSendView,
    TollfreeVerificationView,
    VettingView,
    WhatsAppConsentView,
    WhatsAppRecipientView,
    WhatsAppSenderView,
    WhatsAppTemplateView,
)

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, data_list, fields, path

__all__ = [
    "AsyncSms",
    "AsyncSmsBrands",
    "AsyncSmsCampaigns",
    "AsyncSmsConversations",
    "AsyncSmsTollfreeVerifications",
    "AsyncSmsWhatsApp",
    "Sms",
    "SmsBrands",
    "SmsCampaigns",
    "SmsConversations",
    "SmsTollfreeVerifications",
    "SmsWhatsApp",
]


def _sms_conversations_list(params: dict[str, Any]) -> PageReq[ConversationView]:
    return PageReq("/v1/sms/conversations", ConversationView, fields(params))


def _sms_conversations_get(conversation_id: str) -> Req[ConversationDetailView]:
    return Req(
        "GET",
        path("/v1/sms/conversations/{conversation_id}", conversation_id=conversation_id),
        data(ConversationDetailView),
    )


def _sms_conversations_delete(conversation_id: str) -> Req[ConversationDeleted]:
    return Req(
        "DELETE",
        path("/v1/sms/conversations/{conversation_id}", conversation_id=conversation_id),
        data(ConversationDeleted),
    )


def _sms_conversations_close(conversation_id: str, values: dict[str, Any]) -> Req[ConversationCloseView]:
    return Req(
        "POST",
        path("/v1/sms/conversations/{conversation_id}/close", conversation_id=conversation_id),
        data(ConversationCloseView),
        json=fields(values),
    )


def _sms_conversations_takeover(
    conversation_id: str, values: dict[str, Any]
) -> Req[ConversationTakeoverView]:
    return Req(
        "POST",
        path("/v1/sms/conversations/{conversation_id}/takeover", conversation_id=conversation_id),
        data(ConversationTakeoverView),
        json=fields(values),
    )


def _sms_conversation_messages_list(conversation_id: str, params: dict[str, Any]) -> PageReq[MessageView]:
    return PageReq(
        path("/v1/sms/conversations/{conversation_id}/messages", conversation_id=conversation_id),
        MessageView,
        fields(params),
    )


def _sms_conversation_messages_send(conversation_id: str, values: dict[str, Any]) -> Req[HumanMessageView]:
    return Req(
        "POST",
        path("/v1/sms/conversations/{conversation_id}/messages", conversation_id=conversation_id),
        data(HumanMessageView),
        json=fields(values),
    )


def _tendlc_brands_list(params: dict[str, Any]) -> PageReq[BrandView]:
    return PageReq("/v1/sms/10dlc/brands", BrandView, fields(params))


def _tendlc_brands_create(values: dict[str, Any]) -> Req[BrandView]:
    return Req("POST", "/v1/sms/10dlc/brands", data(BrandView), json=fields(values))


def _tendlc_brands_get(brand_id: str) -> Req[BrandView]:
    return Req("GET", path("/v1/sms/10dlc/brands/{brand_id}", brand_id=brand_id), data(BrandView))


def _tendlc_brands_vetting(brand_id: str, values: dict[str, Any]) -> Req[VettingView]:
    return Req(
        "POST",
        path("/v1/sms/10dlc/brands/{brand_id}/vetting", brand_id=brand_id),
        data(VettingView),
        json=fields(values),
    )


def _tendlc_campaigns_list(params: dict[str, Any]) -> PageReq[CampaignView]:
    return PageReq("/v1/sms/10dlc/campaigns", CampaignView, fields(params))


def _tendlc_campaigns_create(values: dict[str, Any]) -> Req[CampaignView]:
    return Req("POST", "/v1/sms/10dlc/campaigns", data(CampaignView), json=fields(values))


def _tendlc_campaigns_get(campaign_id: str) -> Req[CampaignView]:
    return Req(
        "GET", path("/v1/sms/10dlc/campaigns/{campaign_id}", campaign_id=campaign_id), data(CampaignView)
    )


def _tendlc_campaigns_numbers(campaign_id: str, values: dict[str, Any]) -> Req[NumberAssignView]:
    return Req(
        "POST",
        path("/v1/sms/10dlc/campaigns/{campaign_id}/numbers", campaign_id=campaign_id),
        data(NumberAssignView),
        json=fields(values),
    )


def _tollfree_verifications_create(values: dict[str, Any]) -> Req[TollfreeVerificationView]:
    return Req("POST", "/v1/sms/tollfree_verifications", data(TollfreeVerificationView), json=fields(values))


def _tollfree_verifications_get(request_id: str) -> Req[TollfreeVerificationView]:
    return Req(
        "GET",
        path("/v1/sms/tollfree_verifications/{request_id}", request_id=request_id),
        data(TollfreeVerificationView),
    )


def _sms_send(values: dict[str, Any]) -> Req[SmsSendView]:
    return Req("POST", "/v1/sms/send", data(SmsSendView), json=fields(values))


def _sms_webhook_update(values: dict[str, Any]) -> Req[SmsNumberView]:
    return Req("POST", "/v1/sms/webhook/update", data(SmsNumberView), json=fields(values))


def _whatsapp_senders_list() -> Req[list[WhatsAppSenderView]]:
    return Req("GET", "/v1/sms/whatsapp/senders", data_list(WhatsAppSenderView))


def _whatsapp_senders_connect(values: dict[str, Any]) -> Req[WhatsAppSenderView]:
    return Req("POST", "/v1/sms/whatsapp/senders", data(WhatsAppSenderView), json=fields(values))


def _whatsapp_senders_disconnect(phone_number: str) -> Req[WhatsAppSenderView]:
    return Req(
        "DELETE",
        path("/v1/sms/whatsapp/senders/{phone_number}", phone_number=phone_number),
        data(WhatsAppSenderView),
    )


def _whatsapp_templates_list(params: dict[str, Any]) -> Req[list[WhatsAppTemplateView]]:
    return Req("GET", "/v1/sms/whatsapp/templates", data_list(WhatsAppTemplateView), params=fields(params))


def _whatsapp_recipient_get(params: dict[str, Any]) -> Req[WhatsAppRecipientView]:
    return Req("GET", "/v1/sms/whatsapp/recipient", data(WhatsAppRecipientView), params=fields(params))


def _whatsapp_consent_update(values: dict[str, Any]) -> Req[WhatsAppConsentView]:
    return Req("PUT", "/v1/sms/whatsapp/consent", data(WhatsAppConsentView), json=fields(values))


def _whatsapp_send(values: dict[str, Any]) -> Req[SmsSendView]:
    return Req("POST", "/v1/sms/whatsapp/send", data(SmsSendView), json=fields(values))


class SmsConversations(SyncResource):
    """SMS conversations (blocking)."""

    @operation("sms_conversations_list")
    def list(self, **params: Any) -> SyncCursorPage[ConversationView]:
        """The org's conversations matching every given filter, newest first, without their messages."""
        return self._page(_sms_conversations_list(params))

    @operation("sms_conversations_get")
    def get(self, conversation_id: str, *, timeout: Timeout = None) -> ConversationDetailView:
        """One conversation with all its messages, oldest first."""
        return self._call(_sms_conversations_get(conversation_id), timeout=timeout)

    @operation("sms_conversations_delete")
    def delete(self, conversation_id: str, *, timeout: Timeout = None) -> ConversationDeleted:
        """Delete the conversation with its messages and citations (owner/admin)."""
        return self._call(_sms_conversations_delete(conversation_id), timeout=timeout)

    @operation("sms_conversations_close")
    def close(
        self,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> ConversationCloseView:
        """Close the conversation through its workflow (status change, then summary, disposition and
        `conversation.closed`). A closed thread is `409 CONFLICT`.
        """
        return self._call(_sms_conversations_close(conversation_id, body), idempotency_key, timeout)

    @operation("sms_conversations_takeover")
    def takeover(
        self,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> ConversationTakeoverView:
        """Turn human takeover on (inbound messages are forwarded, the agent stops answering) or off (the
        agent resumes); emits `conversation.human_takeover`. A closed thread is `409 CONFLICT`.
        """
        return self._call(_sms_conversations_takeover(conversation_id, body), idempotency_key, timeout)

    @operation("sms_conversation_messages_list")
    def messages_list(self, conversation_id: str, **params: Any) -> SyncCursorPage[MessageView]:
        """The conversation's messages, oldest first."""
        return self._page(_sms_conversation_messages_list(conversation_id, params))

    @operation("sms_conversation_messages_send")
    def messages_send(
        self,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> HumanMessageView:
        """Send a message as the human agent (`role='human_agent'`). Needs human takeover on, else `force:
        true` (`409 CONFLICT` otherwise, and on a closed thread).
        """
        return self._call(_sms_conversation_messages_send(conversation_id, body), idempotency_key, timeout)


class AsyncSmsConversations(AsyncResource):
    """SMS conversations (asyncio)."""

    @operation("sms_conversations_list")
    async def list(self, **params: Any) -> AsyncCursorPage[ConversationView]:
        """The org's conversations matching every given filter, newest first, without their messages."""
        return await self._page(_sms_conversations_list(params))

    @operation("sms_conversations_get")
    async def get(self, conversation_id: str, *, timeout: Timeout = None) -> ConversationDetailView:
        """One conversation with all its messages, oldest first."""
        return await self._call(_sms_conversations_get(conversation_id), timeout=timeout)

    @operation("sms_conversations_delete")
    async def delete(self, conversation_id: str, *, timeout: Timeout = None) -> ConversationDeleted:
        """Delete the conversation with its messages and citations (owner/admin)."""
        return await self._call(_sms_conversations_delete(conversation_id), timeout=timeout)

    @operation("sms_conversations_close")
    async def close(
        self,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> ConversationCloseView:
        """Close the conversation through its workflow (status change, then summary, disposition and
        `conversation.closed`). A closed thread is `409 CONFLICT`.
        """
        return await self._call(_sms_conversations_close(conversation_id, body), idempotency_key, timeout)

    @operation("sms_conversations_takeover")
    async def takeover(
        self,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> ConversationTakeoverView:
        """Turn human takeover on (inbound messages are forwarded, the agent stops answering) or off (the
        agent resumes); emits `conversation.human_takeover`. A closed thread is `409 CONFLICT`.
        """
        return await self._call(_sms_conversations_takeover(conversation_id, body), idempotency_key, timeout)

    @operation("sms_conversation_messages_list")
    async def messages_list(self, conversation_id: str, **params: Any) -> AsyncCursorPage[MessageView]:
        """The conversation's messages, oldest first."""
        return await self._page(_sms_conversation_messages_list(conversation_id, params))

    @operation("sms_conversation_messages_send")
    async def messages_send(
        self,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> HumanMessageView:
        """Send a message as the human agent (`role='human_agent'`). Needs human takeover on, else `force:
        true` (`409 CONFLICT` otherwise, and on a closed thread).
        """
        return await self._call(
            _sms_conversation_messages_send(conversation_id, body), idempotency_key, timeout
        )


class SmsBrands(SyncResource):
    """10DLC brands (blocking)."""

    @operation("tendlc_brands_list")
    def list(self, **params: Any) -> SyncCursorPage[BrandView]:
        """The org's brands, newest first."""
        return self._page(_tendlc_brands_list(params))

    @operation("tendlc_brands_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BrandView:
        """Store the brand as `draft` and start its registration at Telnyx (the status moves to
        `submitted`, then `verified`, `unverified` or `failed`). `503` when the registration cannot be
        started.
        """
        return self._call(_tendlc_brands_create(body), idempotency_key, timeout)

    @operation("tendlc_brands_get")
    def get(self, brand_id: str, *, timeout: Timeout = None) -> BrandView:
        """One brand."""
        return self._call(_tendlc_brands_get(brand_id), timeout=timeout)

    @operation("tendlc_brands_vetting")
    def vetting(
        self, brand_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VettingView:
        """Order an external vetting of the brand at Telnyx (a higher throughput tier). `409 CONFLICT` when
        the brand is not registered at Telnyx yet or failed; `502 CARRIER_ERROR` when Telnyx refuses.
        """
        return self._call(_tendlc_brands_vetting(brand_id, body), idempotency_key, timeout)


class AsyncSmsBrands(AsyncResource):
    """10DLC brands (asyncio)."""

    @operation("tendlc_brands_list")
    async def list(self, **params: Any) -> AsyncCursorPage[BrandView]:
        """The org's brands, newest first."""
        return await self._page(_tendlc_brands_list(params))

    @operation("tendlc_brands_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BrandView:
        """Store the brand as `draft` and start its registration at Telnyx (the status moves to
        `submitted`, then `verified`, `unverified` or `failed`). `503` when the registration cannot be
        started.
        """
        return await self._call(_tendlc_brands_create(body), idempotency_key, timeout)

    @operation("tendlc_brands_get")
    async def get(self, brand_id: str, *, timeout: Timeout = None) -> BrandView:
        """One brand."""
        return await self._call(_tendlc_brands_get(brand_id), timeout=timeout)

    @operation("tendlc_brands_vetting")
    async def vetting(
        self, brand_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VettingView:
        """Order an external vetting of the brand at Telnyx (a higher throughput tier). `409 CONFLICT` when
        the brand is not registered at Telnyx yet or failed; `502 CARRIER_ERROR` when Telnyx refuses.
        """
        return await self._call(_tendlc_brands_vetting(brand_id, body), idempotency_key, timeout)


class SmsCampaigns(SyncResource):
    """10DLC campaigns (blocking)."""

    @operation("tendlc_campaigns_list")
    def list(self, **params: Any) -> SyncCursorPage[CampaignView]:
        """The org's campaigns, newest first, each with its assigned numbers."""
        return self._page(_tendlc_campaigns_list(params))

    @operation("tendlc_campaigns_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CampaignView:
        """Store the campaign as `draft` and start its registration at Telnyx (`submitted`, then `active`,
        `rejected` or `suspended`). `404 NOT_FOUND` (brand); `409 CONFLICT` when the brand is not
        `verified`/`unverified`; `503` when the registration cannot be started.
        """
        return self._call(_tendlc_campaigns_create(body), idempotency_key, timeout)

    @operation("tendlc_campaigns_get")
    def get(self, campaign_id: str, *, timeout: Timeout = None) -> CampaignView:
        """One campaign with its assigned numbers."""
        return self._call(_tendlc_campaigns_get(campaign_id), timeout=timeout)

    @operation("tendlc_campaigns_numbers")
    def numbers(
        self, campaign_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberAssignView:
        """Assign the numbers to the campaign at Telnyx; the outcome per number."""
        return self._call(_tendlc_campaigns_numbers(campaign_id, body), idempotency_key, timeout)


class AsyncSmsCampaigns(AsyncResource):
    """10DLC campaigns (asyncio)."""

    @operation("tendlc_campaigns_list")
    async def list(self, **params: Any) -> AsyncCursorPage[CampaignView]:
        """The org's campaigns, newest first, each with its assigned numbers."""
        return await self._page(_tendlc_campaigns_list(params))

    @operation("tendlc_campaigns_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CampaignView:
        """Store the campaign as `draft` and start its registration at Telnyx (`submitted`, then `active`,
        `rejected` or `suspended`). `404 NOT_FOUND` (brand); `409 CONFLICT` when the brand is not
        `verified`/`unverified`; `503` when the registration cannot be started.
        """
        return await self._call(_tendlc_campaigns_create(body), idempotency_key, timeout)

    @operation("tendlc_campaigns_get")
    async def get(self, campaign_id: str, *, timeout: Timeout = None) -> CampaignView:
        """One campaign with its assigned numbers."""
        return await self._call(_tendlc_campaigns_get(campaign_id), timeout=timeout)

    @operation("tendlc_campaigns_numbers")
    async def numbers(
        self, campaign_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> NumberAssignView:
        """Assign the numbers to the campaign at Telnyx; the outcome per number."""
        return await self._call(_tendlc_campaigns_numbers(campaign_id, body), idempotency_key, timeout)


class SmsTollfreeVerifications(SyncResource):
    """Toll-free verification requests (blocking)."""

    @operation("tollfree_verifications_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> TollfreeVerificationView:
        """Submit the toll-free numbers for verification at Telnyx; they stay `pending` (no SMS) until
        Telnyx verifies them, polled daily.
        """
        return self._call(_tollfree_verifications_create(body), idempotency_key, timeout)

    @operation("tollfree_verifications_get")
    def get(self, request_id: str, *, timeout: Timeout = None) -> TollfreeVerificationView:
        """The stored status of one verification request and the org's numbers on it."""
        return self._call(_tollfree_verifications_get(request_id), timeout=timeout)


class AsyncSmsTollfreeVerifications(AsyncResource):
    """Toll-free verification requests (asyncio)."""

    @operation("tollfree_verifications_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> TollfreeVerificationView:
        """Submit the toll-free numbers for verification at Telnyx; they stay `pending` (no SMS) until
        Telnyx verifies them, polled daily.
        """
        return await self._call(_tollfree_verifications_create(body), idempotency_key, timeout)

    @operation("tollfree_verifications_get")
    async def get(self, request_id: str, *, timeout: Timeout = None) -> TollfreeVerificationView:
        """The stored status of one verification request and the org's numbers on it."""
        return await self._call(_tollfree_verifications_get(request_id), timeout=timeout)


class SmsWhatsApp(SyncResource):
    """WhatsApp senders, templates, consent and messages (blocking)."""

    @operation("whatsapp_senders_list")
    def list_senders(self, *, timeout: Timeout = None) -> list[WhatsAppSenderView]:
        """The org's numbers with text messaging and their WhatsApp connection."""
        return self._call(_whatsapp_senders_list(), timeout=timeout)

    @operation("whatsapp_senders_connect")
    def connect_sender(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WhatsAppSenderView:
        """Connect a number that is registered for WhatsApp on its Telnyx account, or refresh its status.
        `404 NOT_FOUND` unless it is the org's active number with text messaging; `400
        WHATSAPP_NOT_ENABLED` when it is not registered or not ready; `502` when Telnyx fails.
        """
        return self._call(_whatsapp_senders_connect(body), idempotency_key, timeout)

    @operation("whatsapp_senders_disconnect")
    def disconnect_sender(self, phone_number: str, *, timeout: Timeout = None) -> WhatsAppSenderView:
        """Stop sending and answering on WhatsApp from the number. Its registration at Telnyx stays."""
        return self._call(_whatsapp_senders_disconnect(phone_number), timeout=timeout)

    @operation("whatsapp_templates_list")
    def list_templates(self, *, timeout: Timeout = None, **params: Any) -> list[WhatsAppTemplateView]:
        """The message templates of the WhatsApp Business Account of `agent_number` (required), read from
        Telnyx now.
        """
        return self._call(_whatsapp_templates_list(params), timeout=timeout)

    @operation("whatsapp_recipient_get")
    def get_recipient(self, *, timeout: Timeout = None, **params: Any) -> WhatsAppRecipientView:
        """The WhatsApp consent of `user_number`, and until when `agent_number` may send it free-form text
        (both are required).
        """
        return self._call(_whatsapp_recipient_get(params), timeout=timeout)

    @operation("whatsapp_consent_update")
    def update_consent(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WhatsAppConsentView:
        """Record a user's WhatsApp opt-in or opt-out. `409 CONFLICT` for an opt-in of a user who opted
        out: only the user can undo that, by writing START.
        """
        return self._call(_whatsapp_consent_update(body), idempotency_key, timeout)

    @operation("whatsapp_send")
    def send(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SmsSendView:
        """Queue a WhatsApp message: an approved `template`, or free-form `text` within 24 hours of the
        user's last message (`409 WHATSAPP_WINDOW_CLOSED` after that). `403 WHATSAPP_OPT_IN_REQUIRED`
        without the user's consent.
        """
        return self._call(_whatsapp_send(body), idempotency_key, timeout)


class AsyncSmsWhatsApp(AsyncResource):
    """WhatsApp senders, templates, consent and messages (asyncio)."""

    @operation("whatsapp_senders_list")
    async def list_senders(self, *, timeout: Timeout = None) -> list[WhatsAppSenderView]:
        """The org's numbers with text messaging and their WhatsApp connection."""
        return await self._call(_whatsapp_senders_list(), timeout=timeout)

    @operation("whatsapp_senders_connect")
    async def connect_sender(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WhatsAppSenderView:
        """Connect a number that is registered for WhatsApp on its Telnyx account, or refresh its status.
        `404 NOT_FOUND` unless it is the org's active number with text messaging; `400
        WHATSAPP_NOT_ENABLED` when it is not registered or not ready; `502` when Telnyx fails.
        """
        return await self._call(_whatsapp_senders_connect(body), idempotency_key, timeout)

    @operation("whatsapp_senders_disconnect")
    async def disconnect_sender(self, phone_number: str, *, timeout: Timeout = None) -> WhatsAppSenderView:
        """Stop sending and answering on WhatsApp from the number. Its registration at Telnyx stays."""
        return await self._call(_whatsapp_senders_disconnect(phone_number), timeout=timeout)

    @operation("whatsapp_templates_list")
    async def list_templates(self, *, timeout: Timeout = None, **params: Any) -> list[WhatsAppTemplateView]:
        """The message templates of the WhatsApp Business Account of `agent_number` (required), read from
        Telnyx now.
        """
        return await self._call(_whatsapp_templates_list(params), timeout=timeout)

    @operation("whatsapp_recipient_get")
    async def get_recipient(self, *, timeout: Timeout = None, **params: Any) -> WhatsAppRecipientView:
        """The WhatsApp consent of `user_number`, and until when `agent_number` may send it free-form text
        (both are required).
        """
        return await self._call(_whatsapp_recipient_get(params), timeout=timeout)

    @operation("whatsapp_consent_update")
    async def update_consent(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> WhatsAppConsentView:
        """Record a user's WhatsApp opt-in or opt-out. `409 CONFLICT` for an opt-in of a user who opted
        out: only the user can undo that, by writing START.
        """
        return await self._call(_whatsapp_consent_update(body), idempotency_key, timeout)

    @operation("whatsapp_send")
    async def send(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SmsSendView:
        """Queue a WhatsApp message: an approved `template`, or free-form `text` within 24 hours of the
        user's last message (`409 WHATSAPP_WINDOW_CLOSED` after that). `403 WHATSAPP_OPT_IN_REQUIRED`
        without the user's consent.
        """
        return await self._call(_whatsapp_send(body), idempotency_key, timeout)


class Sms(SyncResource):
    """SMS (blocking)."""

    @cached_property
    def conversations(self) -> SmsConversations:
        """``conversations`` operations."""
        return SmsConversations(self._client)

    @cached_property
    def brands(self) -> SmsBrands:
        """``brands`` operations."""
        return SmsBrands(self._client)

    @cached_property
    def campaigns(self) -> SmsCampaigns:
        """``campaigns`` operations."""
        return SmsCampaigns(self._client)

    @cached_property
    def tollfree_verifications(self) -> SmsTollfreeVerifications:
        """``tollfree_verifications`` operations."""
        return SmsTollfreeVerifications(self._client)

    @cached_property
    def whatsapp(self) -> SmsWhatsApp:
        """``whatsapp`` operations."""
        return SmsWhatsApp(self._client)

    @operation("sms_send")
    def send(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SmsSendView:
        """Queue the first message of a conversation (created, or the pair's active one reused); with
        `generate_first_message` and no content the runner writes it (up to three messages, sent in order).
        """
        return self._call(_sms_send(body), idempotency_key, timeout)

    @operation("sms_webhook_update")
    def webhook_update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SmsNumberView:
        """Merge the keys sent into the number's `sms_config` (`null` clears a key); the full
        configuration.
        """
        return self._call(_sms_webhook_update(body), idempotency_key, timeout)


class AsyncSms(AsyncResource):
    """SMS (asyncio)."""

    @cached_property
    def conversations(self) -> AsyncSmsConversations:
        """``conversations`` operations."""
        return AsyncSmsConversations(self._client)

    @cached_property
    def brands(self) -> AsyncSmsBrands:
        """``brands`` operations."""
        return AsyncSmsBrands(self._client)

    @cached_property
    def campaigns(self) -> AsyncSmsCampaigns:
        """``campaigns`` operations."""
        return AsyncSmsCampaigns(self._client)

    @cached_property
    def tollfree_verifications(self) -> AsyncSmsTollfreeVerifications:
        """``tollfree_verifications`` operations."""
        return AsyncSmsTollfreeVerifications(self._client)

    @cached_property
    def whatsapp(self) -> AsyncSmsWhatsApp:
        """``whatsapp`` operations."""
        return AsyncSmsWhatsApp(self._client)

    @operation("sms_send")
    async def send(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SmsSendView:
        """Queue the first message of a conversation (created, or the pair's active one reused); with
        `generate_first_message` and no content the runner writes it (up to three messages, sent in order).
        """
        return await self._call(_sms_send(body), idempotency_key, timeout)

    @operation("sms_webhook_update")
    async def webhook_update(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> SmsNumberView:
        """Merge the keys sent into the number's `sms_config` (`null` clears a key); the full
        configuration.
        """
        return await self._call(_sms_webhook_update(body), idempotency_key, timeout)
