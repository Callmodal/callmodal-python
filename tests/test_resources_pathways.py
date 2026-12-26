"""``client.pathways`` behaviour (specs/26 §2.2; specs/09): sub-resources, ``import_``, int paths, bodies."""

from __future__ import annotations

import json

import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, CallModal, models
from callmodal._operations import operation_of

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])


@FLAVOURS
async def test_folder_update_keeps_an_explicit_null_parent(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.patch("/v1/pathway/folders/f-1").respond(200, json=example("pathways_folders_update"))

    folder = await materialize(root(flavour, client, aclient).pathways.folders.update("f-1", parent_id=None))

    assert isinstance(folder, models.FolderOne)
    assert json.loads(route.calls.last.request.content) == {"parent_id": None}


@FLAVOURS
async def test_folder_move_posts_the_pathway_ids(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/pathway/folders/f-1/move").respond(200, json=example("pathways_folders_move"))

    await materialize(
        root(flavour, client, aclient).pathways.folders.move("f-1", pathway_ids=["pw-1", "pw-2"])
    )

    assert json.loads(route.calls.last.request.content) == {"pathway_ids": ["pw-1", "pw-2"]}


@FLAVOURS
async def test_import_is_the_import_operation(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    document = {"format": "callmodal.pathway.v1", "name": "Booking"}
    route = api.post("/v1/pathway/import").respond(200, json=example("pathways_import"))
    pathways = root(flavour, client, aclient).pathways

    imported = await materialize(pathways.import_(document=document, name="Copy"))

    assert operation_of(pathways.import_) == "pathways_import"
    assert isinstance(imported, models.Imported)
    assert json.loads(route.calls.last.request.content) == {"document": document, "name": "Copy"}


@FLAVOURS
async def test_version_get_puts_the_version_number_in_the_path(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.get("/v1/pathway/pw-1/version/4").respond(200, json=example("pathways_version_get"))

    detail = await materialize(root(flavour, client, aclient).pathways.versions.get("pw-1", 4))

    assert isinstance(detail, models.PathwayDetail)
    assert route.call_count == 1


@FLAVOURS
async def test_chat_send_and_reset(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    send = api.post("/v1/pathway/chat/ch-1").respond(200, json=example("pathways_chat_send"))
    reset = api.delete("/v1/pathway/chat/ch-1").respond(200, json=example("pathways_chat_reset"))
    pathways = root(flavour, client, aclient).pathways

    reply = await materialize(pathways.chat_send("ch-1", message="Hi", branch_from_turn=2))
    deleted = await materialize(pathways.chat_reset("ch-1"))

    assert isinstance(reply, models.ChatReply)
    assert isinstance(deleted, models.ChatDeleted)
    assert json.loads(send.calls.last.request.content) == {"message": "Hi", "branch_from_turn": 2}
    assert reset.call_count == 1


@FLAVOURS
async def test_delete_and_get_send_their_query(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    delete = api.delete("/v1/pathway/pw-1").respond(200, json=example("pathways_delete"))
    get = api.get("/v1/pathway/pw-1").respond(200, json=example("pathways_get"))
    pathways = root(flavour, client, aclient).pathways

    await materialize(pathways.delete("pw-1", force=True))
    await materialize(pathways.get("pw-1", version="production"))

    assert dict(delete.calls.last.request.url.params) == {"force": "true"}
    assert dict(get.calls.last.request.url.params) == {"version": "production"}


@FLAVOURS
async def test_tests_and_simulations_sub_resources(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    run = api.post("/v1/pathway/pw-1/tests/run").respond(200, json=example("pathways_tests_run"))
    simulate = api.post("/v1/pathway/pw-1/simulations").respond(
        200, json=example("pathways_simulations_create")
    )
    pathways = root(flavour, client, aclient).pathways

    tested = await materialize(pathways.tests.run("pw-1", version=2, test_ids=["t-1"]))
    simulated = await materialize(pathways.simulations.create("pw-1", runs_per_scenario=3))

    assert isinstance(tested, models.RunOne)
    assert isinstance(simulated, models.RunOne)
    assert json.loads(run.calls.last.request.content) == {"version": 2, "test_ids": ["t-1"]}
    assert json.loads(simulate.calls.last.request.content) == {"runs_per_scenario": 3}


@FLAVOURS
async def test_version_save_without_fields_sends_no_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/pathway/pw-1/version").respond(200, json=example("pathways_version_save"))

    await materialize(root(flavour, client, aclient).pathways.versions.save("pw-1"))

    assert route.calls.last.request.content == b""
