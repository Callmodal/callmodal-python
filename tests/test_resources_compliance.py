"""``client.compliance.dnc`` (specs/26 §2.2; specs/23): path quoting, CSV import and export."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import respx
from sdk_ops import example, materialize, multipart_parts, root

from callmodal import AsyncCallModal, CallModal, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
CSV = b"phone_number,reason\n+14155550123,asked\n"


@FLAVOURS
async def test_delete_quotes_the_plus_of_the_number(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.delete(url__regex=r"/v1/dnc/.*").respond(200, json=example("dnc_delete"))

    deleted = await materialize(root(flavour, client, aclient).compliance.dnc.delete("+14155550123"))

    assert isinstance(deleted, models.DncEntryDeleted)
    assert route.calls.last.request.url.raw_path == b"/v1/dnc/%2B14155550123"


@FLAVOURS
async def test_import_sends_one_csv_file_part(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/dnc/import").respond(202, json=example("dnc_import"))

    started = await materialize(
        root(flavour, client, aclient).compliance.dnc.import_(CSV, idempotency_key="i-1")
    )

    assert isinstance(started, models.DncImportStarted)
    request = route.calls.last.request
    assert request.headers["Idempotency-Key"] == "i-1"
    [part] = multipart_parts(request)
    assert (part.name, part.filename, part.content_type, part.content) == ("file", "dnc.csv", "text/csv", CSV)


@FLAVOURS
async def test_import_reads_a_path_under_its_own_name(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter, tmp_path: Path
) -> None:
    source = tmp_path / "opt-outs.csv"
    source.write_bytes(CSV)
    route = api.post("/v1/dnc/import").respond(202, json=example("dnc_import"))

    await materialize(root(flavour, client, aclient).compliance.dnc.import_(source))

    [part] = multipart_parts(route.calls.last.request)
    assert (part.filename, part.content) == ("opt-outs.csv", CSV)


@FLAVOURS
async def test_export_returns_the_csv_text(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    csv = "phone_number,reason,expires_at\n+14155550123,asked,\n"
    api.get("/v1/dnc/export").respond(200, text=csv, headers={"content-type": "text/csv"})

    assert await materialize(root(flavour, client, aclient).compliance.dnc.export()) == csv


@FLAVOURS
async def test_check_and_list_filters(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    check = api.post("/v1/dnc/check").respond(200, json=example("dnc_check"))
    listing = api.get("/v1/dnc").respond(200, json=example("dnc_list"))
    dnc = root(flavour, client, aclient).compliance.dnc

    result = await materialize(dnc.check(phone_numbers=["+14155550123"]))
    page = await materialize(dnc.list(source="import", limit=10))

    assert isinstance(result, models.DncCheckResponse)
    assert json.loads(check.calls.last.request.content) == {"phone_numbers": ["+14155550123"]}
    assert all(isinstance(item, models.DncEntryView) for item in page.data)
    assert dict(listing.calls.last.request.url.params) == {"source": "import", "limit": "10"}
