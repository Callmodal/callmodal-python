"""``client.billing``, ``client.org``, ``client.api_keys``, ``client.analytics``, ``client.usage``,
``client.analysis`` (specs/26 §2.2): behaviour the generic route test does not see.
"""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, CallModal, CallModalError, models
from callmodal.resources import OrgSettingsResource

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
PDF_URL = "https://api.test/files/inv-1.pdf?X-Amz-Expires=900"


@FLAVOURS
async def test_analytics_passes_the_window_filters_through(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/analytics/latency").respond(200, json=example("analytics_latency"))

    view = await materialize(
        root(flavour, client, aclient).analytics.latency(
            from_="2026-12-01T00:00:00Z", interval="day", pathway_id=None
        )
    )

    assert isinstance(view, models.LatencyView)
    assert dict(route.calls.last.request.url.params) == {"from": "2026-12-01T00:00:00Z", "interval": "day"}


@FLAVOURS
async def test_subscription_cancel_sends_a_body_only_when_given(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.delete("/v1/billing/subscription").respond(200, json=example("billing_subscription_cancel"))
    billing = root(flavour, client, aclient).billing

    await materialize(billing.subscription_cancel())
    cancelled = await materialize(billing.subscription_cancel(at_period_end=False))

    assert isinstance(cancelled, models.SubscriptionView)
    assert route.calls[0].request.content == b""
    assert json.loads(route.calls[1].request.content) == {"at_period_end": False}


@FLAVOURS
async def test_subscription_results_are_unions(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/billing/subscription").respond(200, json={"data": None, "errors": None})
    api.post("/v1/billing/subscription").respond(
        200, json={"data": {"checkout_url": "https://checkout.example/s/1"}, "errors": None}
    )
    billing = root(flavour, client, aclient).billing

    current = await materialize(billing.subscription_get())
    created = await materialize(billing.subscription_create(plan="build"))

    assert current is None
    assert isinstance(created, models.CheckoutView)
    assert created.checkout_url == "https://checkout.example/s/1"


@FLAVOURS
async def test_invoice_pdf_returns_the_redirect_location_without_following_it(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/billing/invoices/inv-1/pdf").respond(302, headers={"location": PDF_URL})
    target = api.get("/files/inv-1.pdf").respond(200, content=b"%PDF-1.7")

    url = await materialize(root(flavour, client, aclient).billing.invoice_pdf("inv-1"))

    assert url == PDF_URL
    assert route.call_count == 1
    assert target.call_count == 0


def test_invoice_pdf_is_not_followed_by_a_redirect_following_http_client(api: respx.MockRouter) -> None:
    api.get("/v1/billing/invoices/inv-1/pdf").respond(302, headers={"location": PDF_URL})
    target = api.get("/files/inv-1.pdf").respond(200, content=b"%PDF-1.7")

    with (
        httpx.Client(follow_redirects=True) as http,
        CallModal(api_key="k", base_url="https://api.test", http_client=http) as sdk,
    ):
        assert sdk.billing.invoice_pdf("inv-1") == PDF_URL

    assert target.call_count == 0


@FLAVOURS
async def test_invoice_pdf_redirect_without_location_is_an_error(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/billing/invoices/inv-1/pdf").respond(302)

    with pytest.raises(CallModalError, match="Location"):
        await materialize(root(flavour, client, aclient).billing.invoice_pdf("inv-1"))


@FLAVOURS
async def test_other_operations_still_reject_a_redirect(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/billing/balance").respond(302, headers={"location": PDF_URL})

    with pytest.raises(CallModalError):
        await materialize(root(flavour, client, aclient).billing.balance_get())


@FLAVOURS
async def test_org_secret_names_are_path_quoted_and_the_value_is_the_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.put(url__regex=r"/v1/org/secrets/.*").respond(200, json=example("org_secrets_put"))

    secret = await materialize(root(flavour, client, aclient).org.secrets.put("CRM/TOKEN", value="s3cr3t"))

    assert isinstance(secret, models.OrgSecretView)
    request = route.calls.last.request
    assert request.method == "PUT"
    assert request.url.raw_path == b"/v1/org/secrets/CRM%2FTOKEN"
    assert json.loads(request.content) == {"value": "s3cr3t"}


@FLAVOURS
async def test_org_me_and_sub_accounts(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/me").respond(200, json=example("me_get"))
    created = api.post("/v1/orgs/create").respond(200, json=example("orgs_create"))
    org = root(flavour, client, aclient).org

    me = await materialize(org.me())
    sub = await materialize(org.sub_accounts.create(name="Clinic East", idempotency_key="sub-1"))

    assert isinstance(me, models.MeView)
    assert isinstance(sub, models.SubAccountCreated)
    assert created.calls.last.request.headers["Idempotency-Key"] == "sub-1"
    assert isinstance(client.org.settings, OrgSettingsResource)


@FLAVOURS
async def test_agent_onboarding_routes(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    created = api.post("/v1/agent-onboarding/keys").respond(201, json=example("agent_onboarding_keys_create"))
    polled = api.get("/v1/agent-onboarding/keys/req-1").respond(
        200, json=example("agent_onboarding_keys_get")
    )
    onboarding = root(flavour, client, aclient).api_keys.agent_onboarding

    request = await materialize(onboarding.create(email="dev@example.com"))
    poll = await materialize(onboarding.get("req-1", poll_secret=request.poll_secret))

    assert isinstance(request, models.AgentKeyRequestCreated)
    assert isinstance(poll, models.AgentKeyPoll)
    assert json.loads(created.calls.last.request.content) == {"email": "dev@example.com"}
    assert polled.call_count == 1
    sent = polled.calls.last.request
    assert sent.headers["X-Poll-Secret"] == request.poll_secret
    assert request.poll_secret not in str(sent.url)


@FLAVOURS
async def test_agent_onboarding_poll_requires_the_secret(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    polled = api.get("/v1/agent-onboarding/keys/req-1")
    onboarding = root(flavour, client, aclient).api_keys.agent_onboarding

    with pytest.raises(TypeError, match="poll_secret"):
        await materialize(onboarding.get("req-1"))

    assert not polled.called


@FLAVOURS
async def test_api_key_roll_and_usage_group_by(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    roll = api.post("/v1/api_keys/key-1/roll").respond(200, json=example("api_keys_roll"))
    usage = api.get("/v1/usage").respond(200, json=example("usage_get"))
    sdk = root(flavour, client, aclient)

    rolled = await materialize(sdk.api_keys.roll("key-1", expire_old_in_hours=24))
    view = await materialize(sdk.usage.get(group_by="meter"))

    assert isinstance(rolled, models.ApiKeyCreated)
    assert json.loads(roll.calls.last.request.content) == {"expire_old_in_hours": 24}
    assert isinstance(view, models.CmApiRoutersUsageSchemasUsageView)
    assert usage.calls.last.request.url.params["group_by"] == "meter"


@FLAVOURS
async def test_analysis_sub_resources(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    tag = api.patch("/v1/dispositions/VIP").respond(200, json=example("dispositions_update"))
    runs = api.get("/v1/evals/runs").respond(200, json=example("evals_runs_list"))
    analysis = root(flavour, client, aclient).analysis

    updated = await materialize(analysis.dispositions.update("VIP", description="High value"))
    page = await materialize(analysis.evals.runs_list(call_id="call-1", limit=5))

    assert isinstance(updated, models.DispositionView)
    assert json.loads(tag.calls.last.request.content) == {"description": "High value"}
    assert all(isinstance(item, models.EvalRunView) for item in page.data)
    assert dict(runs.calls.last.request.url.params) == {"call_id": "call-1", "limit": "5"}
