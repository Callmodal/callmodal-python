"""``client.personas`` and ``client.agents`` (envelope endpoints, specs/26 §2.2): unwrapping, cursor pages."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, AsyncCursorPage, CallModal, SyncCursorPage, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])


async def _items(page: Any) -> list[Any]:
    if isinstance(page, AsyncCursorPage):
        return [item async for item in page]
    assert isinstance(page, SyncCursorPage)
    return list(page)


@FLAVOURS
async def test_personas_list_walks_two_pages(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    first = example("personas_list")
    item = first["data"][0]
    second = {"data": [{**item, "name": "Second"}], "errors": None, "pagination": {"has_more": False}}
    first = {**first, "pagination": {"has_more": True, "next_cursor": "c2"}}
    route = api.get("/v1/personas").mock(
        side_effect=lambda request: httpx.Response(
            200, json=second if "cursor" in request.url.params else first
        )
    )

    page = await materialize(root(flavour, client, aclient).personas.list(limit=1, search="sched"))
    personas = await _items(page)

    assert [persona.name for persona in personas] == ["Scheduling assistant", "Second"]
    assert all(isinstance(persona, models.PersonaView) for persona in personas)
    assert [dict(call.request.url.params) for call in route.calls] == [
        {"limit": "1", "search": "sched"},
        {"limit": "1", "search": "sched", "cursor": "c2"},
    ]


@FLAVOURS
async def test_persona_get_and_versions_unwrap_the_envelope(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    api.get("/v1/personas/ps-1").respond(200, json=example("personas_get"))
    api.get("/v1/personas/ps-1/versions").respond(200, json=example("personas_versions"))
    personas = root(flavour, client, aclient).personas

    detail = await materialize(personas.get("ps-1"))
    versions = await materialize(personas.versions("ps-1"))

    assert isinstance(detail, models.PersonaDetail)
    assert versions
    assert all(isinstance(version, models.PersonaVersionView) for version in versions)


@FLAVOURS
async def test_persona_publish_posts_its_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/personas/ps-1/publish").respond(200, json=example("personas_publish"))

    await materialize(
        root(flavour, client, aclient).personas.publish("ps-1", version=2, environment="staging")
    )

    assert json.loads(route.calls.last.request.content) == {"version": 2, "environment": "staging"}


@FLAVOURS
async def test_agent_versions_and_experiments_sub_resources(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    version = api.get("/v1/agents/ag-1/versions/1.2.0").respond(200, json=example("agents_version_get"))
    versions = api.get("/v1/agents/ag-1/versions").respond(200, json=example("agents_versions"))
    start = api.post("/v1/experiments/ex-1/start").respond(200, json=example("experiments_start"))
    agents = root(flavour, client, aclient).agents

    assert isinstance(await materialize(agents.versions.get("ag-1", "1.2.0")), models.AgentVersionView)
    listed = await materialize(agents.versions.list("ag-1", branch="main"))
    started = await materialize(agents.experiments.start("ex-1"))

    assert all(isinstance(item, models.AgentVersionView) for item in listed)
    assert isinstance(started, models.ExperimentView)
    assert version.call_count == 1
    assert dict(versions.calls.last.request.url.params) == {"branch": "main"}
    assert start.calls.last.request.headers["Idempotency-Key"]


@FLAVOURS
async def test_agent_pins_put_the_pins(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.put("/v1/agents/ag-1/pins").respond(200, json=example("agents_pins"))

    agent = await materialize(
        root(flavour, client, aclient).agents.pins("ag-1", production="1.2.0", staging=None)
    )

    assert isinstance(agent, models.AgentView)
    assert json.loads(route.calls.last.request.content) == {"production": "1.2.0", "staging": None}
    assert "Idempotency-Key" not in route.calls.last.request.headers
