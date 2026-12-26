"""``client.knowledge`` (specs/26 §2.2; specs/15): multipart uploads with plain-text fields, pages, search."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import respx
from sdk_ops import example, materialize, multipart_parts, root

from callmodal import AsyncCallModal, AsyncCursorPage, CallModal, SyncCursorPage, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
KB = "KB-0193c5d2-7a41-7c3e-9b1f-2d8e4a6c0f13"


@FLAVOURS
async def test_upload_sends_every_file_and_plain_text_fields(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter, tmp_path: Path
) -> None:
    route = api.post("/v1/knowledge/upload").respond(201, json=example("knowledge_upload"))
    faq = tmp_path / "faq.md"
    faq.write_bytes(b"# FAQ\n")

    result = await materialize(
        root(flavour, client, aclient).knowledge.upload(
            [("menu.pdf", b"%PDF-1.7"), faq, b"plain words"], kb_id=KB, name="Menu", description=None
        )
    )

    assert isinstance(result, models.KbIngestResult)
    parts = multipart_parts(route.calls.last.request)
    files = [(part.name, part.filename, part.content_type, part.content) for part in parts if part.filename]
    assert files == [
        ("file", "menu.pdf", "application/pdf", b"%PDF-1.7"),
        ("file", "faq.md", "text/markdown", b"# FAQ\n"),
        ("file", "document.txt", "text/plain", b"plain words"),
    ]
    assert {part.name: part.content for part in parts if not part.filename} == {
        "kb_id": KB.encode(),
        "name": b"Menu",
    }


@FLAVOURS
async def test_vector_upload_sends_one_file(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/knowledgebases/upload").respond(200, json=example("knowledgebases_upload"))

    result = await materialize(
        root(flavour, client, aclient).knowledge.vectors.upload(
            ("menu.csv", b"dish,price\n"), name="Dinner menu"
        )
    )

    assert isinstance(result, models.VectorCreated)
    parts = multipart_parts(route.calls.last.request)
    assert [(part.name, part.filename, part.content_type) for part in parts if part.filename] == [
        ("file", "menu.csv", "text/csv")
    ]
    assert [(part.name, part.content) for part in parts if not part.filename] == [("name", b"Dinner menu")]


@FLAVOURS
async def test_list_pages_and_search_hits(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    listing = api.get("/v1/knowledge").respond(200, json=example("knowledge_list"))
    search = api.post(f"/v1/knowledge/{KB}/search").respond(200, json=example("knowledge_search"))
    knowledge = root(flavour, client, aclient).knowledge

    page = await materialize(knowledge.list(status="READY", limit=10))
    hits = await materialize(knowledge.search(KB, query="vegan options", top_k=3))

    assert isinstance(page, SyncCursorPage | AsyncCursorPage)
    assert all(isinstance(item, models.KnowledgeBaseView) for item in page.data)
    assert dict(listing.calls.last.request.url.params) == {"status": "READY", "limit": "10"}
    assert isinstance(hits, list)
    assert hits
    assert all(isinstance(hit, models.RetrievalHitView) for hit in hits)
    assert json.loads(search.calls.last.request.content) == {"query": "vegan options", "top_k": 3}


@FLAVOURS
async def test_documents_refresh_quotes_both_ids_and_sends_no_body(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post(url__regex=r"/v1/knowledge/.+/documents/.+/refresh").respond(
        200, json=example("knowledge_documents_refresh")
    )

    result = await materialize(
        root(flavour, client, aclient).knowledge.documents.refresh(KB, "doc/1", idempotency_key="refresh-1")
    )

    request = route.calls.last.request
    assert isinstance(result, models.KbIngestResult)
    assert request.url.raw_path.decode() == f"/v1/knowledge/{KB}/documents/doc%2F1/refresh"
    assert request.content == b""
    assert request.headers["Idempotency-Key"] == "refresh-1"


@FLAVOURS
async def test_update_is_a_patch_and_vectors_update_a_post(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    patch = api.patch(f"/v1/knowledge/{KB}").respond(200, json=example("knowledge_update"))
    post = api.post("/v1/knowledgebases/vs-1").respond(200, json=example("knowledgebases_update"))
    knowledge = root(flavour, client, aclient).knowledge

    view = await materialize(knowledge.update(KB, name="Renamed"))
    vector = await materialize(knowledge.vectors.update("vs-1", description="New"))

    assert isinstance(view, models.KnowledgeBaseView)
    assert isinstance(vector, models.VectorEnvelope)
    assert json.loads(patch.calls.last.request.content) == {"name": "Renamed"}
    assert json.loads(post.calls.last.request.content) == {"description": "New"}
