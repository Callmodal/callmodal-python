"""``client.numbers`` and ``client.accounts`` (specs/26 §2.2; specs/07): queries, aliases, quoted numbers."""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from sdk_ops import example, materialize, openapi, root

from callmodal import AsyncCallModal, CallModal, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
NUMBER = "+16282345678"
QUOTED = "%2B16282345678"


@FLAVOURS
async def test_available_sends_list_filters_as_repeated_query_values(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/numbers/available").respond(200, json=example("numbers_available"))

    result = await materialize(
        root(flavour, client, aclient).numbers.available(area_code="628", features=["sms", "voice"], limit=5)
    )

    assert isinstance(result, models.AvailableNumbersResponse)
    params = route.calls.last.request.url.params
    assert params.get_list("features") == ["sms", "voice"]
    assert (params["area_code"], params["limit"]) == ("628", "5")


@FLAVOURS
@pytest.mark.parametrize(
    "alias", [("purchase", "/numbers/purchase"), ("purchase_v1", "/v1/numbers/purchase")]
)
async def test_purchase_aliases_and_byo_account_header(
    flavour: str, alias: tuple[str, str], client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    method, route_path = alias
    route = api.post(route_path).respond(200, json=example("numbers_purchase"))
    numbers = root(flavour, client, aclient).numbers

    bought = await materialize(getattr(numbers, method)(area_code="628", encrypted_key="ek_1"))
    await materialize(getattr(numbers, method)(phone_number=NUMBER))

    first, second = (call.request for call in route.calls)
    assert isinstance(bought, models.NumberPurchasedResponse)
    assert first.headers["encrypted_key"] == "ek_1"
    assert json.loads(first.content) == {"area_code": "628"}
    assert "encrypted_key" not in second.headers


@FLAVOURS
@pytest.mark.parametrize("method", ["purchase", "purchase_v1"])
async def test_purchase_parses_a_pending_order_202_and_a_completed_200(
    flavour: str, method: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route_path = "/numbers/purchase" if method == "purchase" else "/v1/numbers/purchase"
    pending_body = openapi()["components"]["schemas"]["NumberOrderPendingResponse"]["examples"][0]
    api.post(route_path).mock(
        side_effect=[
            httpx.Response(202, json=pending_body),
            httpx.Response(200, json=example("numbers_purchase")),
        ]
    )
    numbers = root(flavour, client, aclient).numbers

    pending = await materialize(getattr(numbers, method)(area_code="628"))
    bought = await materialize(getattr(numbers, method)(area_code="628"))

    assert isinstance(pending, models.NumberOrderPendingResponse)
    assert (pending.order_status, pending.phone_number) == ("pending", pending_body["phone_number"])
    assert isinstance(bought, models.NumberPurchasedResponse)
    assert bought.inbound == example("numbers_purchase")["inbound"]


@FLAVOURS
async def test_inbound_routes_quote_the_plus_and_release_sends_no_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    get = api.get(f"/v1/inbound/{QUOTED}").respond(200, json=example("inbound_get"))
    update = api.post(f"/v1/inbound/{QUOTED}").respond(200, json=example("inbound_update"))
    release = api.post(f"/v1/inbound/{QUOTED}/release").respond(200, json=example("inbound_release"))
    inbound = root(flavour, client, aclient).numbers.inbound

    number = await materialize(inbound.get(NUMBER))
    await materialize(inbound.update(NUMBER, prompt="Answer politely.", record=True))
    released = await materialize(inbound.release(NUMBER))

    assert isinstance(number, models.InboundNumberResponse)
    assert isinstance(released, models.InboundReleaseResponse)
    assert get.calls.last.request.url.raw_path.decode() == f"/v1/inbound/{QUOTED}"
    assert json.loads(update.calls.last.request.content) == {"prompt": "Answer politely.", "record": True}
    assert release.calls.last.request.content == b""


@FLAVOURS
async def test_label_aliases_hit_both_paths(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    legacy = api.post("/inbound/update_label").respond(200, json=example("inbound_update_label"))
    v1 = api.post("/v1/inbound/update_label").respond(200, json=example("inbound_update_label_v1"))
    inbound = root(flavour, client, aclient).numbers.inbound

    await materialize(inbound.update_label(phone_number=NUMBER, label="Sales"))
    await materialize(inbound.update_label_v1(phone_number=NUMBER, label="Support"))

    assert json.loads(legacy.calls.last.request.content) == {"phone_number": NUMBER, "label": "Sales"}
    assert json.loads(v1.calls.last.request.content) == {"phone_number": NUMBER, "label": "Support"}


@FLAVOURS
async def test_pool_member_delete_quotes_the_number(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.delete(f"/v1/number_pools/np-1/members/{QUOTED}").respond(
        200, json=example("number_pools_members_delete")
    )
    add = api.post("/v1/number_pools/np-1/members").respond(200, json=example("number_pools_members_add"))
    pools = root(flavour, client, aclient).numbers.pools

    detail = await materialize(pools.members_delete("np-1", NUMBER))
    await materialize(pools.members_add("np-1", phone_numbers=[NUMBER]))

    assert isinstance(detail, models.NumberPoolDetail)
    assert route.calls.last.request.url.raw_path.decode() == f"/v1/number_pools/np-1/members/{QUOTED}"
    assert json.loads(add.calls.last.request.content) == {"phone_numbers": [NUMBER]}


@FLAVOURS
async def test_sip_trunk_bodies_and_bodyless_posts(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    create = api.post("/v1/sip_trunks").respond(201, json=example("sip_trunks_create"))
    update = api.patch("/v1/sip_trunks/st-1").respond(200, json=example("sip_trunks_update"))
    add = api.post("/v1/sip_trunks/st-1/numbers").respond(200, json=example("sip_trunks_numbers_add"))
    check = api.post("/v1/sip_trunks/st-1/check").respond(200, json=example("sip_trunks_check"))
    rotate = api.post("/v1/sip_trunks/st-1/rotate_password").respond(
        200, json=example("sip_trunks_rotate_password")
    )
    trunks = root(flavour, client, aclient).numbers.sip_trunks

    created = await materialize(trunks.create(name="Head office PBX", idempotency_key="trunk-1"))
    await materialize(trunks.update("st-1", outbound=None))
    await materialize(trunks.add_numbers("st-1", phone_numbers=[NUMBER], ownership_confirmed=True))
    await materialize(trunks.check("st-1"))
    credentials = await materialize(trunks.rotate_password("st-1"))

    assert isinstance(created, models.SipTrunkCreated)
    assert isinstance(credentials, models.SipTrunkCredentials)
    assert json.loads(create.calls.last.request.content) == {"name": "Head office PBX"}
    assert create.calls.last.request.headers["Idempotency-Key"] == "trunk-1"
    assert json.loads(update.calls.last.request.content) == {"outbound": None}
    assert json.loads(add.calls.last.request.content) == {
        "phone_numbers": [NUMBER],
        "ownership_confirmed": True,
    }
    assert check.calls.last.request.content == b""
    assert rotate.calls.last.request.content == b""


@FLAVOURS
async def test_accounts_create_and_delete_bodies(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    create = api.post("/v1/accounts").respond(200, json=example("accounts_create"))
    delete = api.post("/v1/accounts/delete").respond(200, json=example("accounts_delete"))
    accounts = root(flavour, client, aclient).accounts

    created = await materialize(accounts.create(api_key="KEYabc", name="West"))
    deleted = await materialize(accounts.delete(encrypted_key="ek_1"))

    assert isinstance(created, models.AccountCreatedResponse)
    assert isinstance(deleted, models.AccountDeletedResponse)
    assert json.loads(create.calls.last.request.content) == {"api_key": "KEYabc", "name": "West"}
    assert json.loads(delete.calls.last.request.content) == {"encrypted_key": "ek_1"}
