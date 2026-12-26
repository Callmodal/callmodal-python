"""``client.knowledge``: knowledge bases, their documents, and the legacy vector stores (specs/26 §2.2;
specs/14).
"""

from __future__ import annotations

import builtins
from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    KbChatAnswer,
    KbDiscovery,
    KbDocumentView,
    KbIngestResult,
    KnowledgeBaseDeleted,
    KnowledgeBaseDetail,
    KnowledgeBaseView,
    RetrievalHitView,
    VectorCreated,
    VectorDeleted,
    VectorEnvelope,
    VectorList,
)

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, data_list, fields, model, path
from ._files import FileInput, FileInputs, file_parts, text_form_fields

__all__ = [
    "AsyncKnowledge",
    "AsyncKnowledgeDocuments",
    "AsyncKnowledgeVectors",
    "Knowledge",
    "KnowledgeDocuments",
    "KnowledgeVectors",
]


def _knowledge_documents_list(kb_id: str, params: dict[str, Any]) -> PageReq[KbDocumentView]:
    return PageReq(path("/v1/knowledge/{kb_id}/documents", kb_id=kb_id), KbDocumentView, fields(params))


def _knowledge_documents_delete(kb_id: str, doc_id: str) -> Req[KnowledgeBaseDeleted]:
    return Req(
        "DELETE",
        path("/v1/knowledge/{kb_id}/documents/{doc_id}", kb_id=kb_id, doc_id=doc_id),
        data(KnowledgeBaseDeleted),
    )


def _knowledge_documents_refresh(kb_id: str, doc_id: str) -> Req[KbIngestResult]:
    return Req(
        "POST",
        path("/v1/knowledge/{kb_id}/documents/{doc_id}/refresh", kb_id=kb_id, doc_id=doc_id),
        data(KbIngestResult),
    )


def _knowledgebases_list(params: dict[str, Any]) -> Req[VectorList]:
    return Req("GET", "/v1/knowledgebases", model(VectorList), params=fields(params))


def _knowledgebases_create(values: dict[str, Any]) -> Req[VectorCreated]:
    return Req("POST", "/v1/knowledgebases", model(VectorCreated), json=fields(values))


def _knowledgebases_upload(file: FileInput, values: dict[str, Any]) -> Req[VectorCreated]:
    return Req(
        "POST",
        "/v1/knowledgebases/upload",
        model(VectorCreated),
        files=file_parts("file", file, default_name="document.txt"),
        data=text_form_fields(values),
    )


def _knowledgebases_get(vector_id: str) -> Req[VectorEnvelope]:
    return Req("GET", path("/v1/knowledgebases/{vector_id}", vector_id=vector_id), model(VectorEnvelope))


def _knowledgebases_update(vector_id: str, values: dict[str, Any]) -> Req[VectorEnvelope]:
    return Req(
        "POST",
        path("/v1/knowledgebases/{vector_id}", vector_id=vector_id),
        model(VectorEnvelope),
        json=fields(values),
    )


def _knowledgebases_delete(vector_id: str) -> Req[VectorDeleted]:
    return Req("DELETE", path("/v1/knowledgebases/{vector_id}", vector_id=vector_id), model(VectorDeleted))


def _knowledge_list(params: dict[str, Any]) -> PageReq[KnowledgeBaseView]:
    return PageReq("/v1/knowledge", KnowledgeBaseView, fields(params))


def _knowledge_create(values: dict[str, Any]) -> Req[KnowledgeBaseView]:
    return Req("POST", "/v1/knowledge", data(KnowledgeBaseView), json=fields(values))


def _knowledge_crawl(values: dict[str, Any]) -> Req[KbIngestResult]:
    return Req("POST", "/v1/knowledge/crawl", data(KbIngestResult), json=fields(values))


def _knowledge_crawl_discover(values: dict[str, Any]) -> Req[KbDiscovery]:
    return Req("POST", "/v1/knowledge/crawl/discover", data(KbDiscovery), json=fields(values))


def _knowledge_text(values: dict[str, Any]) -> Req[KbIngestResult]:
    return Req("POST", "/v1/knowledge/text", data(KbIngestResult), json=fields(values))


def _knowledge_upload(file: FileInputs, values: dict[str, Any]) -> Req[KbIngestResult]:
    return Req(
        "POST",
        "/v1/knowledge/upload",
        data(KbIngestResult),
        files=file_parts("file", file, default_name="document.txt"),
        data=text_form_fields(values),
    )


def _knowledge_get(kb_id: str) -> Req[KnowledgeBaseDetail]:
    return Req("GET", path("/v1/knowledge/{kb_id}", kb_id=kb_id), data(KnowledgeBaseDetail))


def _knowledge_update(kb_id: str, values: dict[str, Any]) -> Req[KnowledgeBaseView]:
    return Req(
        "PATCH", path("/v1/knowledge/{kb_id}", kb_id=kb_id), data(KnowledgeBaseView), json=fields(values)
    )


def _knowledge_delete(kb_id: str) -> Req[KnowledgeBaseDeleted]:
    return Req("DELETE", path("/v1/knowledge/{kb_id}", kb_id=kb_id), data(KnowledgeBaseDeleted))


def _knowledge_chat(kb_id: str, values: dict[str, Any]) -> Req[KbChatAnswer]:
    return Req(
        "POST", path("/v1/knowledge/{kb_id}/chat", kb_id=kb_id), data(KbChatAnswer), json=fields(values)
    )


def _knowledge_search(kb_id: str, values: dict[str, Any]) -> Req[builtins.list[RetrievalHitView]]:
    return Req(
        "POST",
        path("/v1/knowledge/{kb_id}/search", kb_id=kb_id),
        data_list(RetrievalHitView),
        json=fields(values),
    )


class KnowledgeDocuments(SyncResource):
    """Documents of a knowledge base (blocking)."""

    @operation("knowledge_documents_list")
    def list(self, kb_id: str, **params: Any) -> SyncCursorPage[KbDocumentView]:
        """A knowledge base's documents, newest first."""
        return self._page(_knowledge_documents_list(kb_id, params))

    @operation("knowledge_documents_delete")
    def delete(self, kb_id: str, doc_id: str, *, timeout: Timeout = None) -> KnowledgeBaseDeleted:
        """Delete a document and its chunks; the knowledge base's counters and status are recomputed."""
        return self._call(_knowledge_documents_delete(kb_id, doc_id), timeout=timeout)

    @operation("knowledge_documents_refresh")
    def refresh(
        self, kb_id: str, doc_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> KbIngestResult:
        """Ingest a document again (any status): a web page is fetched again, a file or text re-processed.
        The knowledge base and the document are `PROCESSING` in the answer.
        """
        return self._call(_knowledge_documents_refresh(kb_id, doc_id), idempotency_key, timeout)


class AsyncKnowledgeDocuments(AsyncResource):
    """Documents of a knowledge base (asyncio)."""

    @operation("knowledge_documents_list")
    async def list(self, kb_id: str, **params: Any) -> AsyncCursorPage[KbDocumentView]:
        """A knowledge base's documents, newest first."""
        return await self._page(_knowledge_documents_list(kb_id, params))

    @operation("knowledge_documents_delete")
    async def delete(self, kb_id: str, doc_id: str, *, timeout: Timeout = None) -> KnowledgeBaseDeleted:
        """Delete a document and its chunks; the knowledge base's counters and status are recomputed."""
        return await self._call(_knowledge_documents_delete(kb_id, doc_id), timeout=timeout)

    @operation("knowledge_documents_refresh")
    async def refresh(
        self, kb_id: str, doc_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> KbIngestResult:
        """Ingest a document again (any status): a web page is fetched again, a file or text re-processed.
        The knowledge base and the document are `PROCESSING` in the answer.
        """
        return await self._call(_knowledge_documents_refresh(kb_id, doc_id), idempotency_key, timeout)


class KnowledgeVectors(SyncResource):
    """Legacy vector stores (``/v1/knowledgebases``) (blocking)."""

    @operation("knowledgebases_list")
    def list(self, *, timeout: Timeout = None, **params: Any) -> VectorList:
        """The org's knowledge bases, newest first."""
        return self._call(_knowledgebases_list(params), timeout=timeout)

    @operation("knowledgebases_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VectorCreated:
        """Create a knowledge base holding `text` as its TEXT document; ingestion runs in the background."""
        return self._call(_knowledgebases_create(body), idempotency_key, timeout)

    @operation("knowledgebases_upload")
    def upload(
        self, file: FileInput, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VectorCreated:
        """Create a knowledge base from one file (multipart `file`, at most 50 MiB) named `name` (else
        after the file) and described `description`; ingestion runs in the background. `file` is one file
        (path, named file object or `(filename, content)` tuple; the server picks the parser by extension,
        bare bytes are sent as `document.txt`); the other fields travel as plain text.
        """
        return self._call(_knowledgebases_upload(file, body), idempotency_key, timeout)

    @operation("knowledgebases_get")
    def get(self, vector_id: str, *, timeout: Timeout = None) -> VectorEnvelope:
        """One knowledge base with its processing state."""
        return self._call(_knowledgebases_get(vector_id), timeout=timeout)

    @operation("knowledgebases_update")
    def update(
        self, vector_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VectorEnvelope:
        """Change the name and/or description; a `text` replaces the knowledge base's TEXT documents (the
        new text is added first, then the earlier ones are deleted).
        """
        return self._call(_knowledgebases_update(vector_id, body), idempotency_key, timeout)

    @operation("knowledgebases_delete")
    def delete(self, vector_id: str, *, timeout: Timeout = None) -> VectorDeleted:
        """Delete a knowledge base; calls and pathways stop retrieving from it at once."""
        return self._call(_knowledgebases_delete(vector_id), timeout=timeout)


class AsyncKnowledgeVectors(AsyncResource):
    """Legacy vector stores (``/v1/knowledgebases``) (asyncio)."""

    @operation("knowledgebases_list")
    async def list(self, *, timeout: Timeout = None, **params: Any) -> VectorList:
        """The org's knowledge bases, newest first."""
        return await self._call(_knowledgebases_list(params), timeout=timeout)

    @operation("knowledgebases_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VectorCreated:
        """Create a knowledge base holding `text` as its TEXT document; ingestion runs in the background."""
        return await self._call(_knowledgebases_create(body), idempotency_key, timeout)

    @operation("knowledgebases_upload")
    async def upload(
        self, file: FileInput, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VectorCreated:
        """Create a knowledge base from one file (multipart `file`, at most 50 MiB) named `name` (else
        after the file) and described `description`; ingestion runs in the background. `file` is one file
        (path, named file object or `(filename, content)` tuple; the server picks the parser by extension,
        bare bytes are sent as `document.txt`); the other fields travel as plain text.
        """
        return await self._call(_knowledgebases_upload(file, body), idempotency_key, timeout)

    @operation("knowledgebases_get")
    async def get(self, vector_id: str, *, timeout: Timeout = None) -> VectorEnvelope:
        """One knowledge base with its processing state."""
        return await self._call(_knowledgebases_get(vector_id), timeout=timeout)

    @operation("knowledgebases_update")
    async def update(
        self, vector_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VectorEnvelope:
        """Change the name and/or description; a `text` replaces the knowledge base's TEXT documents (the
        new text is added first, then the earlier ones are deleted).
        """
        return await self._call(_knowledgebases_update(vector_id, body), idempotency_key, timeout)

    @operation("knowledgebases_delete")
    async def delete(self, vector_id: str, *, timeout: Timeout = None) -> VectorDeleted:
        """Delete a knowledge base; calls and pathways stop retrieving from it at once."""
        return await self._call(_knowledgebases_delete(vector_id), timeout=timeout)


class Knowledge(SyncResource):
    """Knowledge bases (blocking)."""

    @cached_property
    def documents(self) -> KnowledgeDocuments:
        """``documents`` operations."""
        return KnowledgeDocuments(self._client)

    @cached_property
    def vectors(self) -> KnowledgeVectors:
        """``vectors`` operations."""
        return KnowledgeVectors(self._client)

    @operation("knowledge_list")
    def list(self, **params: Any) -> SyncCursorPage[KnowledgeBaseView]:
        """The org's knowledge bases, newest first."""
        return self._page(_knowledge_list(params))

    @operation("knowledge_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KnowledgeBaseView:
        """Create an empty knowledge base (status `COMPLETED`); the plan caps how many an org has."""
        return self._call(_knowledge_create(body), idempotency_key, timeout)

    @operation("knowledge_crawl")
    def crawl(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbIngestResult:
        """Add web pages to `kb_id`, or to a new knowledge base named `name` (else after the first URL):
        with `urls`, one web page document per URL (canonicalized, deduplicated); with `start_url`, one
        document for the start page now and one per further page the same-site crawl stores (`max_pages`,
        `max_depth`, patterns).
        """
        return self._call(_knowledge_crawl(body), idempotency_key, timeout)

    @operation("knowledge_crawl_discover")
    def crawl_discover(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbDiscovery:
        """The pages (at most 500) a crawl from `url` would cover: the site's sitemaps, else the start
        page's same-site links. Robots.txt is respected; the discovery is bounded to 30 s.
        """
        return self._call(_knowledge_crawl_discover(body), idempotency_key, timeout)

    @operation("knowledge_text")
    def text(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbIngestResult:
        """Add a text (Markdown, at most 2 MiB) to `kb_id`, or to a new knowledge base named `name` when
        `kb_id` is absent; ingestion runs in the background.
        """
        return self._call(_knowledge_text(body), idempotency_key, timeout)

    @operation("knowledge_upload")
    def upload(
        self, file: FileInputs, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbIngestResult:
        """Upload 1-20 files (multipart `file`, 50 MiB each) into `kb_id`, or into a new knowledge base
        named `name` (else after the first file) when `kb_id` is absent; ingestion runs in the background.
        `file` is one file or a list (path, named file object or `(filename, content)` tuple; the server
        picks the parser by extension, bare bytes are sent as `document.txt`); the other fields travel as
        plain text.
        """
        return self._call(_knowledge_upload(file, body), idempotency_key, timeout)

    @operation("knowledge_get")
    def get(self, kb_id: str, *, timeout: Timeout = None) -> KnowledgeBaseDetail:
        """A knowledge base with its newest 100 documents."""
        return self._call(_knowledge_get(kb_id), timeout=timeout)

    @operation("knowledge_update")
    def update(
        self, kb_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KnowledgeBaseView:
        """Change a knowledge base's name and/or description."""
        return self._call(_knowledge_update(kb_id, body), idempotency_key, timeout)

    @operation("knowledge_delete")
    def delete(self, kb_id: str, *, timeout: Timeout = None) -> KnowledgeBaseDeleted:
        """Delete a knowledge base; calls and pathways stop retrieving from it at once."""
        return self._call(_knowledge_delete(kb_id), timeout=timeout)

    @operation("knowledge_chat")
    def chat(
        self, kb_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbChatAnswer:
        """Answer a question from the knowledge base's best excerpts with the analysis model; `sources` are
        the excerpts the answer cites as `[n]`, or every retrieved excerpt when it cites none. LLM tokens
        are metered (`llm_tokens_in` / `llm_tokens_out`).
        """
        return self._call(_knowledge_chat(kb_id, body), idempotency_key, timeout)

    @operation("knowledge_search")
    def search(
        self, kb_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> builtins.list[RetrievalHitView]:
        """The knowledge base's best chunks for a query (hybrid vector + keyword search), best first."""
        return self._call(_knowledge_search(kb_id, body), idempotency_key, timeout)


class AsyncKnowledge(AsyncResource):
    """Knowledge bases (asyncio)."""

    @cached_property
    def documents(self) -> AsyncKnowledgeDocuments:
        """``documents`` operations."""
        return AsyncKnowledgeDocuments(self._client)

    @cached_property
    def vectors(self) -> AsyncKnowledgeVectors:
        """``vectors`` operations."""
        return AsyncKnowledgeVectors(self._client)

    @operation("knowledge_list")
    async def list(self, **params: Any) -> AsyncCursorPage[KnowledgeBaseView]:
        """The org's knowledge bases, newest first."""
        return await self._page(_knowledge_list(params))

    @operation("knowledge_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KnowledgeBaseView:
        """Create an empty knowledge base (status `COMPLETED`); the plan caps how many an org has."""
        return await self._call(_knowledge_create(body), idempotency_key, timeout)

    @operation("knowledge_crawl")
    async def crawl(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbIngestResult:
        """Add web pages to `kb_id`, or to a new knowledge base named `name` (else after the first URL):
        with `urls`, one web page document per URL (canonicalized, deduplicated); with `start_url`, one
        document for the start page now and one per further page the same-site crawl stores (`max_pages`,
        `max_depth`, patterns).
        """
        return await self._call(_knowledge_crawl(body), idempotency_key, timeout)

    @operation("knowledge_crawl_discover")
    async def crawl_discover(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbDiscovery:
        """The pages (at most 500) a crawl from `url` would cover: the site's sitemaps, else the start
        page's same-site links. Robots.txt is respected; the discovery is bounded to 30 s.
        """
        return await self._call(_knowledge_crawl_discover(body), idempotency_key, timeout)

    @operation("knowledge_text")
    async def text(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbIngestResult:
        """Add a text (Markdown, at most 2 MiB) to `kb_id`, or to a new knowledge base named `name` when
        `kb_id` is absent; ingestion runs in the background.
        """
        return await self._call(_knowledge_text(body), idempotency_key, timeout)

    @operation("knowledge_upload")
    async def upload(
        self, file: FileInputs, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbIngestResult:
        """Upload 1-20 files (multipart `file`, 50 MiB each) into `kb_id`, or into a new knowledge base
        named `name` (else after the first file) when `kb_id` is absent; ingestion runs in the background.
        `file` is one file or a list (path, named file object or `(filename, content)` tuple; the server
        picks the parser by extension, bare bytes are sent as `document.txt`); the other fields travel as
        plain text.
        """
        return await self._call(_knowledge_upload(file, body), idempotency_key, timeout)

    @operation("knowledge_get")
    async def get(self, kb_id: str, *, timeout: Timeout = None) -> KnowledgeBaseDetail:
        """A knowledge base with its newest 100 documents."""
        return await self._call(_knowledge_get(kb_id), timeout=timeout)

    @operation("knowledge_update")
    async def update(
        self, kb_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KnowledgeBaseView:
        """Change a knowledge base's name and/or description."""
        return await self._call(_knowledge_update(kb_id, body), idempotency_key, timeout)

    @operation("knowledge_delete")
    async def delete(self, kb_id: str, *, timeout: Timeout = None) -> KnowledgeBaseDeleted:
        """Delete a knowledge base; calls and pathways stop retrieving from it at once."""
        return await self._call(_knowledge_delete(kb_id), timeout=timeout)

    @operation("knowledge_chat")
    async def chat(
        self, kb_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> KbChatAnswer:
        """Answer a question from the knowledge base's best excerpts with the analysis model; `sources` are
        the excerpts the answer cites as `[n]`, or every retrieved excerpt when it cites none. LLM tokens
        are metered (`llm_tokens_in` / `llm_tokens_out`).
        """
        return await self._call(_knowledge_chat(kb_id, body), idempotency_key, timeout)

    @operation("knowledge_search")
    async def search(
        self, kb_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> builtins.list[RetrievalHitView]:
        """The knowledge base's best chunks for a query (hybrid vector + keyword search), best first."""
        return await self._call(_knowledge_search(kb_id, body), idempotency_key, timeout)
