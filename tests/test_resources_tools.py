"""``client.tools`` behaviour (specs/26 §2.2; specs/14) and the shared request helpers."""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from pydantic import BaseModel
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, CallModal, models
from callmodal.resources._base import data_list, fields, model, path

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])


class _Header(BaseModel):
    name: str
    value: str | None = None


@FLAVOURS
async def test_create_dumps_nested_models_and_keeps_api_names(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/tools").respond(200, json=example("tools_create"))

    created = await materialize(
        root(flavour, client, aclient).tools.create(
            name="lookup", url="https://crm.test/lookup", headers=[_Header(name="X-Key")], timeout=5.0
        )
    )

    assert isinstance(created, models.ToolCreated)
    assert json.loads(route.calls.last.request.content) == {
        "name": "lookup",
        "url": "https://crm.test/lookup",
        "headers": [{"name": "X-Key"}],
    }


@FLAVOURS
async def test_test_list_and_delete(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    test = api.post("/v1/tools/TL-1/test").respond(200, json=example("tools_test"))
    listing = api.get("/v1/tools").respond(200, json=example("tools_list"))
    delete = api.delete("/v1/tools/TL-1").respond(200, json=example("tools_delete"))
    tools = root(flavour, client, aclient).tools

    result = await materialize(tools.test("TL-1", input={"q": 1}, variables={"name": "Ana"}))
    listed = await materialize(tools.list(search="crm", limit=5))
    await materialize(tools.delete("TL-1", force=True))

    assert isinstance(result, models.ToolTestResult)
    assert isinstance(listed, models.ToolList)
    assert json.loads(test.calls.last.request.content) == {"input": {"q": 1}, "variables": {"name": "Ana"}}
    assert dict(listing.calls.last.request.url.params) == {"search": "crm", "limit": "5"}
    assert dict(delete.calls.last.request.url.params) == {"force": "true"}


def test_path_quotes_every_value() -> None:
    assert path("/v1/x/{a}/y/{b}", a="a/b", b=3) == "/v1/x/a%2Fb/y/3"


def test_fields_map_trailing_underscores_and_tuples() -> None:
    assert fields({"from_": "+1", "ids": ("a", "b"), "_": 1}) == {"from": "+1", "ids": ["a", "b"], "_": 1}


def test_parsers_of_empty_and_odd_bodies() -> None:
    assert data_list(models.AgentVersionView)(httpx.Response(200, json={"data": {"not": "a list"}})) == []
    with pytest.raises(ValueError, match="validation error"):
        model(models.ToolDeleted)(httpx.Response(204))
