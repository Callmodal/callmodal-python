"""``client.batches`` behaviour (specs/26 §2.2; specs/11): CSV multipart uploads, optional stop bodies."""

from __future__ import annotations

import io
import json
from email import message_from_bytes
from email.message import Message
from pathlib import Path
from typing import Any

import pytest
import respx
from sdk_ops import example, materialize, root

from callmodal import AsyncCallModal, CallModal, models
from callmodal.resources._files import file_part, form_fields

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
CSV = b"Phone,First name\n+14155550123,Ana\n"


def _parts(content_type: str, body: bytes) -> dict[str, tuple[str | None, bytes, str]]:
    """``{field name: (filename, payload, content type)}`` of a multipart body."""
    message = message_from_bytes(f"Content-Type: {content_type}\r\n\r\n".encode() + body)
    parts: dict[str, tuple[str | None, bytes, str]] = {}
    for part in message.get_payload():
        assert isinstance(part, Message)
        name = part.get_param("name", header="content-disposition")
        payload = part.get_payload(decode=True)
        assert isinstance(name, str)
        assert isinstance(payload, bytes)
        parts[name] = (part.get_filename(), payload, part.get_content_type())
    return parts


@FLAVOURS
async def test_csv_sends_the_file_and_json_encoded_fields(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v2/batches/csv").respond(200, json=example("batches_csv"))

    created = await materialize(
        root(flavour, client, aclient).batches.csv(
            ("leads.csv", CSV),
            mapping={"phone_number": "Phone", "request_data": {"name": "First name"}},
            global_={"task": "Confirm the booking for {{name}}.", "consent_attestation": True},
            label="Friday reservations",
            dedupe=False,
            encrypted_key=None,
            idempotency_key="csv-1",
        )
    )

    assert isinstance(created, models.BatchCreateResponse)
    request = route.calls.last.request
    parts = _parts(request.headers["content-type"], request.content)
    assert parts["file"] == ("leads.csv", CSV, "text/csv")
    assert json.loads(parts["mapping"][1]) == {
        "phone_number": "Phone",
        "request_data": {"name": "First name"},
    }
    assert json.loads(parts["global"][1]) == {
        "task": "Confirm the booking for {{name}}.",
        "consent_attestation": True,
    }
    assert parts["label"][1] == b'"Friday reservations"'
    assert parts["dedupe"][1] == b"false"
    assert "encrypted_key" not in parts
    assert request.headers["Idempotency-Key"] == "csv-1"


@FLAVOURS
async def test_csv_preview_accepts_a_path(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter, tmp_path: Path
) -> None:
    source = tmp_path / "leads.csv"
    source.write_bytes(CSV)
    route = api.post("/v2/batches/csv/preview").respond(200, json=example("batches_csv_preview"))

    preview = await materialize(root(flavour, client, aclient).batches.csv_preview(source))

    assert isinstance(preview, models.BatchCsvPreviewResponse)
    request = route.calls.last.request
    assert _parts(request.headers["content-type"], request.content) == {
        "file": ("leads.csv", CSV, "text/csv")
    }


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (CSV, ("batch.csv", CSV, "text/csv")),
        (("a.csv", CSV), ("a.csv", CSV, "text/csv")),
        (("a.csv", CSV, "application/csv"), ("a.csv", CSV, "application/csv")),
    ],
)
def test_file_part_forms(value: Any, expected: tuple[str, bytes, str]) -> None:
    assert file_part(value, default_name="batch.csv", content_type="text/csv") == expected


def test_file_part_takes_the_name_of_an_open_file(tmp_path: Path) -> None:
    source = tmp_path / "people.csv"
    source.write_bytes(CSV)
    with source.open("rb") as handle:
        name, content, kind = file_part(handle, default_name="batch.csv")

    assert (name, content is handle, kind) == ("people.csv", True, "text/csv")


def test_file_part_of_an_anonymous_stream_uses_the_default_name() -> None:
    stream = io.BytesIO(CSV)

    assert file_part(stream, default_name="batch.csv")[0] == "batch.csv"


def test_form_fields_encode_json_and_drop_none() -> None:
    assert form_fields({"label": "x", "dedupe": True, "global_": {"a": 1}, "encrypted_key": None}) == {
        "label": '"x"',
        "dedupe": "true",
        "global": '{"a": 1}',
    }


@FLAVOURS
async def test_stop_sends_a_body_only_when_given(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    v2 = api.post("/v2/batches/b-1/stop").respond(200, json=example("batches_stop"))
    v1 = api.post("/v1/batches/b-1/stop").respond(200, json=example("batches_v1_stop"))
    batches = root(flavour, client, aclient).batches

    await materialize(batches.stop("b-1"))
    await materialize(batches.v1_stop("b-1", hangup_active=True))

    assert v2.calls.last.request.content == b""
    assert json.loads(v1.calls.last.request.content) == {"hangup_active": True}


@FLAVOURS
async def test_logs_and_list_send_their_query(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    logs = api.get("/v2/batches/b-1/logs").respond(200, json=example("batches_logs"))
    listing = api.get("/v2/batches/list").respond(200, json=example("batches_list"))
    batches = root(flavour, client, aclient).batches

    assert isinstance(
        await materialize(batches.logs("b-1", status="failed", limit=50)), models.BatchLogsResponse
    )
    assert isinstance(await materialize(batches.list(take=10, cursor="c2")), models.BatchListResponse)

    assert dict(logs.calls.last.request.url.params) == {"status": "failed", "limit": "50"}
    assert dict(listing.calls.last.request.url.params) == {"take": "10", "cursor": "c2"}
