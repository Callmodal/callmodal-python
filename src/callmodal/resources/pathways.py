"""``client.pathways``: Conversational Pathways, folders, versions, tests (specs/26 §2.2; specs/09)."""

from __future__ import annotations

from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal.models import (
    BuilderProposal,
    ChatCreated,
    ChatDeleted,
    ChatReply,
    CodeTestResponse,
    ExportBody,
    FolderDeleted,
    FolderList,
    FolderMoved,
    FolderOne,
    Imported,
    PathwayCreated,
    PathwayDeleted,
    PathwayDetail,
    PathwayList,
    PathwayUpdated,
    PathwayValidated,
    Promoted,
    Published,
    RegressionSaved,
    RegressionView,
    Reverted,
    RunList,
    RunOne,
    TemplateInstalled,
    TemplateList,
    TemplateOne,
    UnitTestDeleted,
    UnitTestList,
    UnitTestOne,
    VersionSaved,
    VoiceTestTokenResponse,
)
from callmodal.models import (
    PathwayVersions as PathwayVersionsModel,
)

from ._base import AsyncResource, Req, SyncResource, Timeout, fields, model, optional_body, path

__all__ = [
    "AsyncPathwayBuilder",
    "AsyncPathwayFolders",
    "AsyncPathwaySimulations",
    "AsyncPathwayTemplates",
    "AsyncPathwayTests",
    "AsyncPathwayVersions",
    "AsyncPathways",
    "PathwayBuilder",
    "PathwayFolders",
    "PathwaySimulations",
    "PathwayTemplates",
    "PathwayTests",
    "PathwayVersions",
    "Pathways",
]


def _pathways_folders_list() -> Req[FolderList]:
    return Req("GET", "/v1/pathway/folders", model(FolderList))


def _pathways_folders_create(values: dict[str, Any]) -> Req[FolderOne]:
    return Req("POST", "/v1/pathway/folders", model(FolderOne), json=fields(values))


def _pathways_folders_delete(folder_id: str) -> Req[FolderDeleted]:
    return Req("DELETE", path("/v1/pathway/folders/{folder_id}", folder_id=folder_id), model(FolderDeleted))


def _pathways_folders_get(folder_id: str) -> Req[FolderOne]:
    return Req("GET", path("/v1/pathway/folders/{folder_id}", folder_id=folder_id), model(FolderOne))


def _pathways_folders_update(folder_id: str, values: dict[str, Any]) -> Req[FolderOne]:
    return Req(
        "PATCH",
        path("/v1/pathway/folders/{folder_id}", folder_id=folder_id),
        model(FolderOne),
        json=fields(values),
    )


def _pathways_folders_move(folder_id: str, values: dict[str, Any]) -> Req[FolderMoved]:
    return Req(
        "POST",
        path("/v1/pathway/folders/{folder_id}/move", folder_id=folder_id),
        model(FolderMoved),
        json=fields(values),
    )


def _pathways_versions_list(pathway_id: str) -> Req[PathwayVersionsModel]:
    return Req(
        "GET", path("/v1/pathway/{pathway_id}/versions", pathway_id=pathway_id), model(PathwayVersionsModel)
    )


def _pathways_version_get(pathway_id: str, version_number: int) -> Req[PathwayDetail]:
    return Req(
        "GET",
        path(
            "/v1/pathway/{pathway_id}/version/{version_number}",
            pathway_id=pathway_id,
            version_number=version_number,
        ),
        model(PathwayDetail),
    )


def _pathways_version_save(pathway_id: str, values: dict[str, Any]) -> Req[VersionSaved]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/version", pathway_id=pathway_id),
        model(VersionSaved),
        json=optional_body(values),
    )


def _pathways_tests_list(pathway_id: str, params: dict[str, Any]) -> Req[UnitTestList]:
    return Req(
        "GET",
        path("/v1/pathway/{pathway_id}/tests", pathway_id=pathway_id),
        model(UnitTestList),
        params=fields(params),
    )


def _pathways_tests_create(pathway_id: str, values: dict[str, Any]) -> Req[UnitTestOne]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/tests", pathway_id=pathway_id),
        model(UnitTestOne),
        json=fields(values),
    )


def _pathways_tests_from_call(pathway_id: str, values: dict[str, Any]) -> Req[UnitTestOne]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/tests/from_call", pathway_id=pathway_id),
        model(UnitTestOne),
        json=fields(values),
    )


def _pathways_tests_run(pathway_id: str, values: dict[str, Any]) -> Req[RunOne]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/tests/run", pathway_id=pathway_id),
        model(RunOne),
        json=fields(values),
    )


def _pathways_tests_delete(pathway_id: str, test_id: str) -> Req[UnitTestDeleted]:
    return Req(
        "DELETE",
        path("/v1/pathway/{pathway_id}/tests/{test_id}", pathway_id=pathway_id, test_id=test_id),
        model(UnitTestDeleted),
    )


def _pathways_tests_get(pathway_id: str, test_id: str) -> Req[UnitTestOne]:
    return Req(
        "GET",
        path("/v1/pathway/{pathway_id}/tests/{test_id}", pathway_id=pathway_id, test_id=test_id),
        model(UnitTestOne),
    )


def _pathways_tests_update(pathway_id: str, test_id: str, values: dict[str, Any]) -> Req[UnitTestOne]:
    return Req(
        "PATCH",
        path("/v1/pathway/{pathway_id}/tests/{test_id}", pathway_id=pathway_id, test_id=test_id),
        model(UnitTestOne),
        json=fields(values),
    )


def _pathways_simulations_create(pathway_id: str, values: dict[str, Any]) -> Req[RunOne]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/simulations", pathway_id=pathway_id),
        model(RunOne),
        json=fields(values),
    )


def _pathways_list(params: dict[str, Any]) -> Req[PathwayList]:
    return Req("GET", "/v1/pathway", model(PathwayList), params=fields(params))


def _pathways_create(values: dict[str, Any]) -> Req[PathwayCreated]:
    return Req("POST", "/v1/pathway/create", model(PathwayCreated), json=fields(values))


def _pathways_delete(pathway_id: str, params: dict[str, Any]) -> Req[PathwayDeleted]:
    return Req(
        "DELETE",
        path("/v1/pathway/{pathway_id}", pathway_id=pathway_id),
        model(PathwayDeleted),
        params=fields(params),
    )


def _pathways_get(pathway_id: str, params: dict[str, Any]) -> Req[PathwayDetail]:
    return Req(
        "GET",
        path("/v1/pathway/{pathway_id}", pathway_id=pathway_id),
        model(PathwayDetail),
        params=fields(params),
    )


def _pathways_update(pathway_id: str, values: dict[str, Any]) -> Req[PathwayUpdated]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}", pathway_id=pathway_id),
        model(PathwayUpdated),
        json=fields(values),
    )


def _pathways_duplicate(pathway_id: str, values: dict[str, Any]) -> Req[PathwayCreated]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/duplicate", pathway_id=pathway_id),
        model(PathwayCreated),
        json=optional_body(values),
    )


def _pathways_export(pathway_id: str, params: dict[str, Any]) -> Req[ExportBody]:
    return Req(
        "GET",
        path("/v1/pathway/{pathway_id}/export", pathway_id=pathway_id),
        model(ExportBody),
        params=fields(params),
    )


def _pathways_promote(pathway_id: str) -> Req[Promoted]:
    return Req("POST", path("/v1/pathway/{pathway_id}/promote", pathway_id=pathway_id), model(Promoted))


def _pathways_publish(pathway_id: str, values: dict[str, Any]) -> Req[Published]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/publish", pathway_id=pathway_id),
        model(Published),
        json=optional_body(values),
    )


def _pathways_revert(pathway_id: str, values: dict[str, Any]) -> Req[Reverted]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/revert", pathway_id=pathway_id),
        model(Reverted),
        json=fields(values),
    )


def _pathways_import(values: dict[str, Any]) -> Req[Imported]:
    return Req("POST", "/v1/pathway/import", model(Imported), json=fields(values))


def _pathways_validate(pathway_id: str, values: dict[str, Any]) -> Req[PathwayValidated]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/validate", pathway_id=pathway_id),
        model(PathwayValidated),
        json=optional_body(values),
    )


def _pathways_chat_create(values: dict[str, Any]) -> Req[ChatCreated]:
    return Req("POST", "/v1/pathway/chat/create", model(ChatCreated), json=fields(values))


def _pathways_chat_send(chat_id: str, values: dict[str, Any]) -> Req[ChatReply]:
    return Req(
        "POST", path("/v1/pathway/chat/{chat_id}", chat_id=chat_id), model(ChatReply), json=fields(values)
    )


def _pathways_chat_reset(chat_id: str) -> Req[ChatDeleted]:
    return Req("DELETE", path("/v1/pathway/chat/{chat_id}", chat_id=chat_id), model(ChatDeleted))


def _pathways_code_test(values: dict[str, Any]) -> Req[CodeTestResponse]:
    return Req("POST", "/v1/pathway/code/test", model(CodeTestResponse), json=fields(values))


def _pathways_regression_get(pathway_id: str) -> Req[RegressionView]:
    return Req(
        "GET", path("/v1/pathway/{pathway_id}/regression", pathway_id=pathway_id), model(RegressionView)
    )


def _pathways_regression_put(pathway_id: str, values: dict[str, Any]) -> Req[RegressionSaved]:
    return Req(
        "PUT",
        path("/v1/pathway/{pathway_id}/regression", pathway_id=pathway_id),
        model(RegressionSaved),
        json=fields(values),
    )


def _pathways_runs_list(pathway_id: str, params: dict[str, Any]) -> Req[RunList]:
    return Req(
        "GET",
        path("/v1/pathway/{pathway_id}/runs", pathway_id=pathway_id),
        model(RunList),
        params=fields(params),
    )


def _pathways_runs_get(pathway_id: str, run_id: str) -> Req[RunOne]:
    return Req(
        "GET",
        path("/v1/pathway/{pathway_id}/runs/{run_id}", pathway_id=pathway_id, run_id=run_id),
        model(RunOne),
    )


def _pathways_voice_test_token(pathway_id: str, values: dict[str, Any]) -> Req[VoiceTestTokenResponse]:
    return Req(
        "POST",
        path("/v1/pathway/{pathway_id}/test/voice-token", pathway_id=pathway_id),
        model(VoiceTestTokenResponse),
        json=fields(values),
    )


def _pathway_templates_list(params: dict[str, Any]) -> Req[TemplateList]:
    return Req("GET", "/v1/pathway/templates", model(TemplateList), params=fields(params))


def _pathway_templates_get(template_id: str) -> Req[TemplateOne]:
    return Req(
        "GET", path("/v1/pathway/templates/{template_id}", template_id=template_id), model(TemplateOne)
    )


def _pathway_templates_install(template_id: str, values: dict[str, Any]) -> Req[TemplateInstalled]:
    return Req(
        "POST",
        path("/v1/pathway/templates/{template_id}/install", template_id=template_id),
        model(TemplateInstalled),
        json=fields(values),
    )


class PathwayTemplates(SyncResource):
    """Ready-made pathways to install."""

    @operation("pathway_templates_list")
    def list(self, *, category: str | None = None, timeout: Timeout = None) -> TemplateList:
        """The template catalogue, optionally one ``category``."""
        params = {} if category is None else {"category": category}
        return self._call(_pathway_templates_list(params), timeout=timeout)

    @operation("pathway_templates_get")
    def get(self, template_id: str, *, timeout: Timeout = None) -> TemplateOne:
        """One template with its graph and the setup values an install needs."""
        return self._call(_pathway_templates_get(template_id), timeout=timeout)

    @operation("pathway_templates_install")
    def install(
        self,
        template_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> TemplateInstalled:
        """Create a draft pathway (and its unit tests) in the org from a template."""
        return self._call(_pathway_templates_install(template_id, body), idempotency_key, timeout)


class AsyncPathwayTemplates(AsyncResource):
    """Ready-made pathways to install (asyncio)."""

    @operation("pathway_templates_list")
    async def list(self, *, category: str | None = None, timeout: Timeout = None) -> TemplateList:
        """The template catalogue, optionally one ``category``."""
        params = {} if category is None else {"category": category}
        return await self._call(_pathway_templates_list(params), timeout=timeout)

    @operation("pathway_templates_get")
    async def get(self, template_id: str, *, timeout: Timeout = None) -> TemplateOne:
        """One template with its graph and the setup values an install needs."""
        return await self._call(_pathway_templates_get(template_id), timeout=timeout)

    @operation("pathway_templates_install")
    async def install(
        self,
        template_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> TemplateInstalled:
        """Create a draft pathway (and its unit tests) in the org from a template."""
        return await self._call(_pathway_templates_install(template_id, body), idempotency_key, timeout)


def _pathway_builder_generate(values: dict[str, Any]) -> Req[BuilderProposal]:
    return Req("POST", "/v1/pathway/builder/generate", model(BuilderProposal), json=fields(values))


def _pathway_builder_revise(values: dict[str, Any]) -> Req[BuilderProposal]:
    return Req("POST", "/v1/pathway/builder/revise", model(BuilderProposal), json=fields(values))


class PathwayBuilder(SyncResource):
    """Draft pathways proposed from a plain-language description."""

    @operation("pathway_builder_generate")
    def generate(self, *, timeout: Timeout = None, **body: Any) -> BuilderProposal:
        """Propose a complete draft pathway for the ``description`` in the body; nothing is saved."""
        return self._call(_pathway_builder_generate(body), timeout=timeout)

    @operation("pathway_builder_revise")
    def revise(self, *, timeout: Timeout = None, **body: Any) -> BuilderProposal:
        """Propose a change to the draft graph in the body for its ``instruction``; nothing is saved."""
        return self._call(_pathway_builder_revise(body), timeout=timeout)


class AsyncPathwayBuilder(AsyncResource):
    """Draft pathways proposed from a plain-language description (asyncio)."""

    @operation("pathway_builder_generate")
    async def generate(self, *, timeout: Timeout = None, **body: Any) -> BuilderProposal:
        """Propose a complete draft pathway for the ``description`` in the body; nothing is saved."""
        return await self._call(_pathway_builder_generate(body), timeout=timeout)

    @operation("pathway_builder_revise")
    async def revise(self, *, timeout: Timeout = None, **body: Any) -> BuilderProposal:
        """Propose a change to the draft graph in the body for its ``instruction``; nothing is saved."""
        return await self._call(_pathway_builder_revise(body), timeout=timeout)


class PathwayFolders(SyncResource):
    """Pathway folders (blocking)."""

    @operation("pathways_folders_list")
    def list(self, *, timeout: Timeout = None) -> FolderList:
        """Every pathway folder of the org, ordered by name."""
        return self._call(_pathways_folders_list(), timeout=timeout)

    @operation("pathways_folders_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> FolderOne:
        """Create a folder at the root or under ``parent_id`` (at most 5 levels deep)."""
        return self._call(_pathways_folders_create(body), idempotency_key, timeout)

    @operation("pathways_folders_delete")
    def delete(self, folder_id: str, *, timeout: Timeout = None) -> FolderDeleted:
        """Delete a folder; its pathways and sub-folders move to its parent (or the root)."""
        return self._call(_pathways_folders_delete(folder_id), timeout=timeout)

    @operation("pathways_folders_get")
    def get(self, folder_id: str, *, timeout: Timeout = None) -> FolderOne:
        """One pathway folder."""
        return self._call(_pathways_folders_get(folder_id), timeout=timeout)

    @operation("pathways_folders_update")
    def update(self, folder_id: str, *, timeout: Timeout = None, **body: Any) -> FolderOne:
        """Rename a folder or move it under another folder (``parent_id: null`` = root)."""
        return self._call(_pathways_folders_update(folder_id, body), timeout=timeout)

    @operation("pathways_folders_move")
    def move(
        self, folder_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> FolderMoved:
        """Put live pathways into the folder; nothing moves when any id is unknown."""
        return self._call(_pathways_folders_move(folder_id, body), idempotency_key, timeout)


class AsyncPathwayFolders(AsyncResource):
    """Pathway folders (asyncio)."""

    @operation("pathways_folders_list")
    async def list(self, *, timeout: Timeout = None) -> FolderList:
        """Every pathway folder of the org, ordered by name."""
        return await self._call(_pathways_folders_list(), timeout=timeout)

    @operation("pathways_folders_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> FolderOne:
        """Create a folder at the root or under ``parent_id`` (at most 5 levels deep)."""
        return await self._call(_pathways_folders_create(body), idempotency_key, timeout)

    @operation("pathways_folders_delete")
    async def delete(self, folder_id: str, *, timeout: Timeout = None) -> FolderDeleted:
        """Delete a folder; its pathways and sub-folders move to its parent (or the root)."""
        return await self._call(_pathways_folders_delete(folder_id), timeout=timeout)

    @operation("pathways_folders_get")
    async def get(self, folder_id: str, *, timeout: Timeout = None) -> FolderOne:
        """One pathway folder."""
        return await self._call(_pathways_folders_get(folder_id), timeout=timeout)

    @operation("pathways_folders_update")
    async def update(self, folder_id: str, *, timeout: Timeout = None, **body: Any) -> FolderOne:
        """Rename a folder or move it under another folder (``parent_id: null`` = root)."""
        return await self._call(_pathways_folders_update(folder_id, body), timeout=timeout)

    @operation("pathways_folders_move")
    async def move(
        self, folder_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> FolderMoved:
        """Put live pathways into the folder; nothing moves when any id is unknown."""
        return await self._call(_pathways_folders_move(folder_id, body), idempotency_key, timeout)


class PathwayVersions(SyncResource):
    """Pathway versions (blocking)."""

    @operation("pathways_versions_list")
    def list(self, pathway_id: str, *, timeout: Timeout = None) -> PathwayVersionsModel:
        """Every version of the pathway, newest first, with its environment pins."""
        return self._call(_pathways_versions_list(pathway_id), timeout=timeout)

    @operation("pathways_version_get")
    def get(self, pathway_id: str, version_number: int, *, timeout: Timeout = None) -> PathwayDetail:
        """The pathway with the graph of one version (same body as ``GET /v1/pathway/{id}?version=n``)."""
        return self._call(_pathways_version_get(pathway_id, version_number), timeout=timeout)

    @operation("pathways_version_save")
    def save(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VersionSaved:
        """Freeze the draft as a saved version and open the next draft."""
        return self._call(_pathways_version_save(pathway_id, body), idempotency_key, timeout)


class AsyncPathwayVersions(AsyncResource):
    """Pathway versions (asyncio)."""

    @operation("pathways_versions_list")
    async def list(self, pathway_id: str, *, timeout: Timeout = None) -> PathwayVersionsModel:
        """Every version of the pathway, newest first, with its environment pins."""
        return await self._call(_pathways_versions_list(pathway_id), timeout=timeout)

    @operation("pathways_version_get")
    async def get(self, pathway_id: str, version_number: int, *, timeout: Timeout = None) -> PathwayDetail:
        """The pathway with the graph of one version (same body as ``GET /v1/pathway/{id}?version=n``)."""
        return await self._call(_pathways_version_get(pathway_id, version_number), timeout=timeout)

    @operation("pathways_version_save")
    async def save(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VersionSaved:
        """Freeze the draft as a saved version and open the next draft."""
        return await self._call(_pathways_version_save(pathway_id, body), idempotency_key, timeout)


class PathwayTests(SyncResource):
    """Pathway unit tests (blocking)."""

    @operation("pathways_tests_list")
    def list(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> UnitTestList:
        """The pathway's unit tests, newest first."""
        return self._call(_pathways_tests_list(pathway_id, params), timeout=timeout)

    @operation("pathways_tests_create")
    def create(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> UnitTestOne:
        """Create a unit test: the caller says ``user_message`` on ``node_id`` after ``history``."""
        return self._call(_pathways_tests_create(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_tests_from_call")
    def from_call(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> UnitTestOne:
        """Create a unit test from a caller turn of a call that ran this pathway."""
        return self._call(_pathways_tests_from_call(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_tests_run")
    def run(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> RunOne:
        """Run unit tests (all, or the given ids) on a version; the run starts ``queued`` and is read
        through ``GET /runs/{run_id}``.
        """
        return self._call(_pathways_tests_run(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_tests_delete")
    def delete(self, pathway_id: str, test_id: str, *, timeout: Timeout = None) -> UnitTestDeleted:
        """Delete a unit test (past run results keep their copy)."""
        return self._call(_pathways_tests_delete(pathway_id, test_id), timeout=timeout)

    @operation("pathways_tests_get")
    def get(self, pathway_id: str, test_id: str, *, timeout: Timeout = None) -> UnitTestOne:
        """One unit test of the pathway."""
        return self._call(_pathways_tests_get(pathway_id, test_id), timeout=timeout)

    @operation("pathways_tests_update")
    def update(self, pathway_id: str, test_id: str, *, timeout: Timeout = None, **body: Any) -> UnitTestOne:
        """Change a unit test; sent non-null fields replace the stored ones (``expected`` as a whole)."""
        return self._call(_pathways_tests_update(pathway_id, test_id, body), timeout=timeout)


class AsyncPathwayTests(AsyncResource):
    """Pathway unit tests (asyncio)."""

    @operation("pathways_tests_list")
    async def list(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> UnitTestList:
        """The pathway's unit tests, newest first."""
        return await self._call(_pathways_tests_list(pathway_id, params), timeout=timeout)

    @operation("pathways_tests_create")
    async def create(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> UnitTestOne:
        """Create a unit test: the caller says ``user_message`` on ``node_id`` after ``history``."""
        return await self._call(_pathways_tests_create(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_tests_from_call")
    async def from_call(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> UnitTestOne:
        """Create a unit test from a caller turn of a call that ran this pathway."""
        return await self._call(_pathways_tests_from_call(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_tests_run")
    async def run(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> RunOne:
        """Run unit tests (all, or the given ids) on a version; the run starts ``queued`` and is read
        through ``GET /runs/{run_id}``.
        """
        return await self._call(_pathways_tests_run(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_tests_delete")
    async def delete(self, pathway_id: str, test_id: str, *, timeout: Timeout = None) -> UnitTestDeleted:
        """Delete a unit test (past run results keep their copy)."""
        return await self._call(_pathways_tests_delete(pathway_id, test_id), timeout=timeout)

    @operation("pathways_tests_get")
    async def get(self, pathway_id: str, test_id: str, *, timeout: Timeout = None) -> UnitTestOne:
        """One unit test of the pathway."""
        return await self._call(_pathways_tests_get(pathway_id, test_id), timeout=timeout)

    @operation("pathways_tests_update")
    async def update(
        self, pathway_id: str, test_id: str, *, timeout: Timeout = None, **body: Any
    ) -> UnitTestOne:
        """Change a unit test; sent non-null fields replace the stored ones (``expected`` as a whole)."""
        return await self._call(_pathways_tests_update(pathway_id, test_id, body), timeout=timeout)


class PathwaySimulations(SyncResource):
    """Pathway simulations (blocking)."""

    @operation("pathways_simulations_create")
    def create(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> RunOne:
        """Simulate callers: an LLM plays each scenario's persona against a version
        ``runs_per_scenario`` times and every conversation is graded against the scenario's goal; the
        run starts ``queued`` and is read through ``GET /runs/{run_id}``.
        """
        return self._call(_pathways_simulations_create(pathway_id, body), idempotency_key, timeout)


class AsyncPathwaySimulations(AsyncResource):
    """Pathway simulations (asyncio)."""

    @operation("pathways_simulations_create")
    async def create(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> RunOne:
        """Simulate callers: an LLM plays each scenario's persona against a version
        ``runs_per_scenario`` times and every conversation is graded against the scenario's goal; the
        run starts ``queued`` and is read through ``GET /runs/{run_id}``.
        """
        return await self._call(_pathways_simulations_create(pathway_id, body), idempotency_key, timeout)


class Pathways(SyncResource):
    """Conversational Pathways (blocking)."""

    @cached_property
    def folders(self) -> PathwayFolders:
        """``folders`` operations."""
        return PathwayFolders(self._client)

    @cached_property
    def versions(self) -> PathwayVersions:
        """``versions`` operations."""
        return PathwayVersions(self._client)

    @cached_property
    def tests(self) -> PathwayTests:
        """``tests`` operations."""
        return PathwayTests(self._client)

    @cached_property
    def simulations(self) -> PathwaySimulations:
        """``simulations`` operations."""
        return PathwaySimulations(self._client)

    @cached_property
    def builder(self) -> PathwayBuilder:
        """``builder`` operations."""
        return PathwayBuilder(self._client)

    @cached_property
    def templates(self) -> PathwayTemplates:
        """``templates`` operations."""
        return PathwayTemplates(self._client)

    @operation("pathways_list")
    def list(self, *, timeout: Timeout = None, **params: Any) -> PathwayList:
        """The org's live pathways, newest first."""
        return self._call(_pathways_list(params), timeout=timeout)

    @operation("pathways_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayCreated:
        """Create a pathway and its draft version 1 (a single start node when no graph is given)."""
        return self._call(_pathways_create(body), idempotency_key, timeout)

    @operation("pathways_delete")
    def delete(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> PathwayDeleted:
        """Soft-delete a pathway that nothing live references (or any pathway with ``force``)."""
        return self._call(_pathways_delete(pathway_id, params), timeout=timeout)

    @operation("pathways_get")
    def get(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> PathwayDetail:
        """One pathway with the graph of the selected version."""
        return self._call(_pathways_get(pathway_id, params), timeout=timeout)

    @operation("pathways_update")
    def update(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayUpdated:
        """Update the draft; graph parts replace the stored ones and are validated in save mode."""
        return self._call(_pathways_update(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_duplicate")
    def duplicate(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayCreated:
        """Copy one version of the pathway into a new pathway (draft v1)."""
        return self._call(_pathways_duplicate(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_export")
    def export(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> ExportBody:
        """The ``callmodal.pathway.v1`` document of the selected version."""
        return self._call(_pathways_export(pathway_id, params), timeout=timeout)

    @operation("pathways_promote")
    def promote(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> Promoted:
        """Pin the staging version to production."""
        return self._call(_pathways_promote(pathway_id), idempotency_key, timeout)

    @operation("pathways_publish")
    def publish(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> Published:
        """Validate a version in publish mode and pin it to production or staging, gated by the
        regression suite when it runs: a blocking suite of at most 20 unit tests runs in the request
        (409 ``CONFLICT`` with ``details.run_id`` when it does not pass), a larger one answers
        ``pending_regression`` and the worker publishes once the run passes.
        """
        return self._call(_pathways_publish(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_revert")
    def revert(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> Reverted:
        """Replace the draft graph with a copy of an earlier version."""
        return self._call(_pathways_revert(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_import")
    def import_(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> Imported:
        """Create a pathway from our export or a compat export; missing tools/KBs are kept and reported."""
        return self._call(_pathways_import(body), idempotency_key, timeout)

    @operation("pathways_validate")
    def validate(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayValidated:
        """Validate the draft or a supplied graph; issues are returned, never raised."""
        return self._call(_pathways_validate(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_chat_create")
    def chat_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ChatCreated:
        """Start a text simulation of a pathway version; the start node's opening comes back at once."""
        return self._call(_pathways_chat_create(body), idempotency_key, timeout)

    @operation("pathways_chat_send")
    def chat_send(
        self, chat_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ChatReply:
        """Send the caller's message; with ``branch_from_turn`` the chat forks into a new ``chat_id``."""
        return self._call(_pathways_chat_send(chat_id, body), idempotency_key, timeout)

    @operation("pathways_chat_reset")
    def chat_reset(self, chat_id: str, *, timeout: Timeout = None) -> ChatDeleted:
        """Delete the chat (reset: start a new one with ``/create``)."""
        return self._call(_pathways_chat_reset(chat_id), timeout=timeout)

    @operation("pathways_code_test")
    def code_test(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CodeTestResponse:
        """Run a Custom Code node's code in the sandbox with sample input (optionally `deno check` it
        first).
        """
        return self._call(_pathways_code_test(body), idempotency_key, timeout)

    @operation("pathways_regression_get")
    def regression_get(self, pathway_id: str, *, timeout: Timeout = None) -> RegressionView:
        """The regression suite settings stored in the pathway's draft."""
        return self._call(_pathways_regression_get(pathway_id), timeout=timeout)

    @operation("pathways_regression_put")
    def regression_put(self, pathway_id: str, *, timeout: Timeout = None, **body: Any) -> RegressionSaved:
        """Replace the regression suite settings of the pathway's draft (omitted keys take their defaults)."""
        return self._call(_pathways_regression_put(pathway_id, body), timeout=timeout)

    @operation("pathways_runs_list")
    def runs_list(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> RunList:
        """The pathway's unit, simulation, and regression runs, newest first (without results)."""
        return self._call(_pathways_runs_list(pathway_id, params), timeout=timeout)

    @operation("pathways_runs_get")
    def runs_get(self, pathway_id: str, run_id: str, *, timeout: Timeout = None) -> RunOne:
        """One run of the pathway with its results."""
        return self._call(_pathways_runs_get(pathway_id, run_id), timeout=timeout)

    @operation("pathways_voice_test_token")
    def voice_test_token(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceTestTokenResponse:
        """A single-use token for a browser voice test of a pathway version over the widget socket."""
        return self._call(_pathways_voice_test_token(pathway_id, body), idempotency_key, timeout)


class AsyncPathways(AsyncResource):
    """Conversational Pathways (asyncio)."""

    @cached_property
    def folders(self) -> AsyncPathwayFolders:
        """``folders`` operations."""
        return AsyncPathwayFolders(self._client)

    @cached_property
    def versions(self) -> AsyncPathwayVersions:
        """``versions`` operations."""
        return AsyncPathwayVersions(self._client)

    @cached_property
    def tests(self) -> AsyncPathwayTests:
        """``tests`` operations."""
        return AsyncPathwayTests(self._client)

    @cached_property
    def simulations(self) -> AsyncPathwaySimulations:
        """``simulations`` operations."""
        return AsyncPathwaySimulations(self._client)

    @cached_property
    def builder(self) -> AsyncPathwayBuilder:
        """``builder`` operations."""
        return AsyncPathwayBuilder(self._client)

    @cached_property
    def templates(self) -> AsyncPathwayTemplates:
        """``templates`` operations."""
        return AsyncPathwayTemplates(self._client)

    @operation("pathways_list")
    async def list(self, *, timeout: Timeout = None, **params: Any) -> PathwayList:
        """The org's live pathways, newest first."""
        return await self._call(_pathways_list(params), timeout=timeout)

    @operation("pathways_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayCreated:
        """Create a pathway and its draft version 1 (a single start node when no graph is given)."""
        return await self._call(_pathways_create(body), idempotency_key, timeout)

    @operation("pathways_delete")
    async def delete(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> PathwayDeleted:
        """Soft-delete a pathway that nothing live references (or any pathway with ``force``)."""
        return await self._call(_pathways_delete(pathway_id, params), timeout=timeout)

    @operation("pathways_get")
    async def get(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> PathwayDetail:
        """One pathway with the graph of the selected version."""
        return await self._call(_pathways_get(pathway_id, params), timeout=timeout)

    @operation("pathways_update")
    async def update(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayUpdated:
        """Update the draft; graph parts replace the stored ones and are validated in save mode."""
        return await self._call(_pathways_update(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_duplicate")
    async def duplicate(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayCreated:
        """Copy one version of the pathway into a new pathway (draft v1)."""
        return await self._call(_pathways_duplicate(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_export")
    async def export(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> ExportBody:
        """The ``callmodal.pathway.v1`` document of the selected version."""
        return await self._call(_pathways_export(pathway_id, params), timeout=timeout)

    @operation("pathways_promote")
    async def promote(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None
    ) -> Promoted:
        """Pin the staging version to production."""
        return await self._call(_pathways_promote(pathway_id), idempotency_key, timeout)

    @operation("pathways_publish")
    async def publish(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> Published:
        """Validate a version in publish mode and pin it to production or staging, gated by the
        regression suite when it runs: a blocking suite of at most 20 unit tests runs in the request
        (409 ``CONFLICT`` with ``details.run_id`` when it does not pass), a larger one answers
        ``pending_regression`` and the worker publishes once the run passes.
        """
        return await self._call(_pathways_publish(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_revert")
    async def revert(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> Reverted:
        """Replace the draft graph with a copy of an earlier version."""
        return await self._call(_pathways_revert(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_import")
    async def import_(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> Imported:
        """Create a pathway from our export or a compat export; missing tools/KBs are kept and reported."""
        return await self._call(_pathways_import(body), idempotency_key, timeout)

    @operation("pathways_validate")
    async def validate(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> PathwayValidated:
        """Validate the draft or a supplied graph; issues are returned, never raised."""
        return await self._call(_pathways_validate(pathway_id, body), idempotency_key, timeout)

    @operation("pathways_chat_create")
    async def chat_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ChatCreated:
        """Start a text simulation of a pathway version; the start node's opening comes back at once."""
        return await self._call(_pathways_chat_create(body), idempotency_key, timeout)

    @operation("pathways_chat_send")
    async def chat_send(
        self, chat_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> ChatReply:
        """Send the caller's message; with ``branch_from_turn`` the chat forks into a new ``chat_id``."""
        return await self._call(_pathways_chat_send(chat_id, body), idempotency_key, timeout)

    @operation("pathways_chat_reset")
    async def chat_reset(self, chat_id: str, *, timeout: Timeout = None) -> ChatDeleted:
        """Delete the chat (reset: start a new one with ``/create``)."""
        return await self._call(_pathways_chat_reset(chat_id), timeout=timeout)

    @operation("pathways_code_test")
    async def code_test(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CodeTestResponse:
        """Run a Custom Code node's code in the sandbox with sample input (optionally `deno check` it
        first).
        """
        return await self._call(_pathways_code_test(body), idempotency_key, timeout)

    @operation("pathways_regression_get")
    async def regression_get(self, pathway_id: str, *, timeout: Timeout = None) -> RegressionView:
        """The regression suite settings stored in the pathway's draft."""
        return await self._call(_pathways_regression_get(pathway_id), timeout=timeout)

    @operation("pathways_regression_put")
    async def regression_put(
        self, pathway_id: str, *, timeout: Timeout = None, **body: Any
    ) -> RegressionSaved:
        """Replace the regression suite settings of the pathway's draft (omitted keys take their defaults)."""
        return await self._call(_pathways_regression_put(pathway_id, body), timeout=timeout)

    @operation("pathways_runs_list")
    async def runs_list(self, pathway_id: str, *, timeout: Timeout = None, **params: Any) -> RunList:
        """The pathway's unit, simulation, and regression runs, newest first (without results)."""
        return await self._call(_pathways_runs_list(pathway_id, params), timeout=timeout)

    @operation("pathways_runs_get")
    async def runs_get(self, pathway_id: str, run_id: str, *, timeout: Timeout = None) -> RunOne:
        """One run of the pathway with its results."""
        return await self._call(_pathways_runs_get(pathway_id, run_id), timeout=timeout)

    @operation("pathways_voice_test_token")
    async def voice_test_token(
        self, pathway_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceTestTokenResponse:
        """A single-use token for a browser voice test of a pathway version over the widget socket."""
        return await self._call(_pathways_voice_test_token(pathway_id, body), idempotency_key, timeout)
