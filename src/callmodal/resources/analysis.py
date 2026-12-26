"""``client.analysis``: post-call analysis set-up — dispositions, citation schemas and evals (specs/26 §2.2;
specs/17).
"""

from __future__ import annotations

import builtins
from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal._pagination import AsyncCursorPage, SyncCursorPage
from callmodal.models import (
    CitationSchemaDeleted,
    CitationSchemaView,
    DispositionDeleted,
    DispositionView,
    EvalRunsStarted,
    EvalRunView,
    EvalSetupDeleted,
    EvalSetupDetail,
    EvalSetupView,
)

from ._base import AsyncResource, PageReq, Req, SyncResource, Timeout, data, data_list, fields, path

__all__ = [
    "Analysis",
    "AnalysisCitationSchemas",
    "AnalysisDispositions",
    "AnalysisEvals",
    "AsyncAnalysis",
    "AsyncAnalysisCitationSchemas",
    "AsyncAnalysisDispositions",
    "AsyncAnalysisEvals",
]


def _dispositions_list() -> Req[builtins.list[DispositionView]]:
    return Req("GET", "/v1/dispositions", data_list(DispositionView))


def _dispositions_create(values: dict[str, Any]) -> Req[DispositionView]:
    return Req("POST", "/v1/dispositions", data(DispositionView), json=fields(values))


def _dispositions_delete(tag: str) -> Req[DispositionDeleted]:
    return Req("DELETE", path("/v1/dispositions/{tag}", tag=tag), data(DispositionDeleted))


def _dispositions_update(tag: str, values: dict[str, Any]) -> Req[DispositionView]:
    return Req("PATCH", path("/v1/dispositions/{tag}", tag=tag), data(DispositionView), json=fields(values))


def _citation_schemas_list(params: dict[str, Any]) -> PageReq[CitationSchemaView]:
    return PageReq("/v1/citation_schemas", CitationSchemaView, fields(params))


def _citation_schemas_create(values: dict[str, Any]) -> Req[CitationSchemaView]:
    return Req("POST", "/v1/citation_schemas", data(CitationSchemaView), json=fields(values))


def _citation_schemas_delete(citation_schema_id: str) -> Req[CitationSchemaDeleted]:
    return Req(
        "DELETE",
        path("/v1/citation_schemas/{citation_schema_id}", citation_schema_id=citation_schema_id),
        data(CitationSchemaDeleted),
    )


def _citation_schemas_get(citation_schema_id: str) -> Req[CitationSchemaView]:
    return Req(
        "GET",
        path("/v1/citation_schemas/{citation_schema_id}", citation_schema_id=citation_schema_id),
        data(CitationSchemaView),
    )


def _citation_schemas_update(citation_schema_id: str, values: dict[str, Any]) -> Req[CitationSchemaView]:
    return Req(
        "PATCH",
        path("/v1/citation_schemas/{citation_schema_id}", citation_schema_id=citation_schema_id),
        data(CitationSchemaView),
        json=fields(values),
    )


def _evals_run(values: dict[str, Any]) -> Req[EvalRunsStarted]:
    return Req("POST", "/v1/evals/run", data(EvalRunsStarted), json=fields(values))


def _evals_runs_list(params: dict[str, Any]) -> PageReq[EvalRunView]:
    return PageReq("/v1/evals/runs", EvalRunView, fields(params))


def _evals_runs_get(eval_run_id: str) -> Req[EvalRunView]:
    return Req("GET", path("/v1/evals/runs/{eval_run_id}", eval_run_id=eval_run_id), data(EvalRunView))


def _evals_setups_list(params: dict[str, Any]) -> PageReq[EvalSetupView]:
    return PageReq("/v1/evals/setups", EvalSetupView, fields(params))


def _evals_setups_create(values: dict[str, Any]) -> Req[EvalSetupDetail]:
    return Req("POST", "/v1/evals/setups", data(EvalSetupDetail), json=fields(values))


def _evals_setups_delete(eval_setup_id: str) -> Req[EvalSetupDeleted]:
    return Req(
        "DELETE",
        path("/v1/evals/setups/{eval_setup_id}", eval_setup_id=eval_setup_id),
        data(EvalSetupDeleted),
    )


def _evals_setups_get(eval_setup_id: str) -> Req[EvalSetupDetail]:
    return Req(
        "GET", path("/v1/evals/setups/{eval_setup_id}", eval_setup_id=eval_setup_id), data(EvalSetupDetail)
    )


def _evals_setups_versions_create(eval_setup_id: str, values: dict[str, Any]) -> Req[EvalSetupDetail]:
    return Req(
        "POST",
        path("/v1/evals/setups/{eval_setup_id}/versions", eval_setup_id=eval_setup_id),
        data(EvalSetupDetail),
        json=fields(values),
    )


class AnalysisDispositions(SyncResource):
    """Disposition tags (blocking)."""

    @operation("dispositions_list")
    def list(self, *, timeout: Timeout = None) -> builtins.list[DispositionView]:
        """The built-in tags (`built_in: true`, fixed order), then the org's custom tags by tag."""
        return self._call(_dispositions_list(), timeout=timeout)

    @operation("dispositions_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DispositionView:
        """Create a custom tag. ``409 CONFLICT`` for a built-in, system, or existing tag; ``400
        INVALID_INPUT`` past 100 custom tags (``details.limit``).
        """
        return self._call(_dispositions_create(body), idempotency_key, timeout)

    @operation("dispositions_delete")
    def delete(self, tag: str, *, timeout: Timeout = None) -> DispositionDeleted:
        """Delete a custom tag (calls keep the tag they were classified with); built-in tags answer ``409
        CONFLICT``.
        """
        return self._call(_dispositions_delete(tag), timeout=timeout)

    @operation("dispositions_update")
    def update(
        self, tag: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DispositionView:
        """Change a custom tag's description; built-in tags answer ``409 CONFLICT``."""
        return self._call(_dispositions_update(tag, body), idempotency_key, timeout)


class AsyncAnalysisDispositions(AsyncResource):
    """Disposition tags (asyncio)."""

    @operation("dispositions_list")
    async def list(self, *, timeout: Timeout = None) -> builtins.list[DispositionView]:
        """The built-in tags (`built_in: true`, fixed order), then the org's custom tags by tag."""
        return await self._call(_dispositions_list(), timeout=timeout)

    @operation("dispositions_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DispositionView:
        """Create a custom tag. ``409 CONFLICT`` for a built-in, system, or existing tag; ``400
        INVALID_INPUT`` past 100 custom tags (``details.limit``).
        """
        return await self._call(_dispositions_create(body), idempotency_key, timeout)

    @operation("dispositions_delete")
    async def delete(self, tag: str, *, timeout: Timeout = None) -> DispositionDeleted:
        """Delete a custom tag (calls keep the tag they were classified with); built-in tags answer ``409
        CONFLICT``.
        """
        return await self._call(_dispositions_delete(tag), timeout=timeout)

    @operation("dispositions_update")
    async def update(
        self, tag: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> DispositionView:
        """Change a custom tag's description; built-in tags answer ``409 CONFLICT``."""
        return await self._call(_dispositions_update(tag, body), idempotency_key, timeout)


class AnalysisCitationSchemas(SyncResource):
    """Citation schemas (blocking)."""

    @operation("citation_schemas_list")
    def list(self, **params: Any) -> SyncCursorPage[CitationSchemaView]:
        """The org's citation schemas, newest first."""
        return self._page(_citation_schemas_list(params))

    @operation("citation_schemas_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CitationSchemaView:
        """Create a schema (Scale or Enterprise plan, else ``403 FEATURE_NOT_IN_PLAN``). A condition must
        suit its variable's type (``400 INVALID_INPUT`` otherwise).
        """
        return self._call(_citation_schemas_create(body), idempotency_key, timeout)

    @operation("citation_schemas_delete")
    def delete(self, citation_schema_id: str, *, timeout: Timeout = None) -> CitationSchemaDeleted:
        """Delete a schema and the citations extracted with it."""
        return self._call(_citation_schemas_delete(citation_schema_id), timeout=timeout)

    @operation("citation_schemas_get")
    def get(self, citation_schema_id: str, *, timeout: Timeout = None) -> CitationSchemaView:
        """One citation schema."""
        return self._call(_citation_schemas_get(citation_schema_id), timeout=timeout)

    @operation("citation_schemas_update")
    def update(
        self,
        citation_schema_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> CitationSchemaView:
        """Change any subset of name, description, and variables (the list is replaced as a whole)."""
        return self._call(_citation_schemas_update(citation_schema_id, body), idempotency_key, timeout)


class AsyncAnalysisCitationSchemas(AsyncResource):
    """Citation schemas (asyncio)."""

    @operation("citation_schemas_list")
    async def list(self, **params: Any) -> AsyncCursorPage[CitationSchemaView]:
        """The org's citation schemas, newest first."""
        return await self._page(_citation_schemas_list(params))

    @operation("citation_schemas_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> CitationSchemaView:
        """Create a schema (Scale or Enterprise plan, else ``403 FEATURE_NOT_IN_PLAN``). A condition must
        suit its variable's type (``400 INVALID_INPUT`` otherwise).
        """
        return await self._call(_citation_schemas_create(body), idempotency_key, timeout)

    @operation("citation_schemas_delete")
    async def delete(self, citation_schema_id: str, *, timeout: Timeout = None) -> CitationSchemaDeleted:
        """Delete a schema and the citations extracted with it."""
        return await self._call(_citation_schemas_delete(citation_schema_id), timeout=timeout)

    @operation("citation_schemas_get")
    async def get(self, citation_schema_id: str, *, timeout: Timeout = None) -> CitationSchemaView:
        """One citation schema."""
        return await self._call(_citation_schemas_get(citation_schema_id), timeout=timeout)

    @operation("citation_schemas_update")
    async def update(
        self,
        citation_schema_id: str,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> CitationSchemaView:
        """Change any subset of name, description, and variables (the list is replaced as a whole)."""
        return await self._call(_citation_schemas_update(citation_schema_id, body), idempotency_key, timeout)


class AnalysisEvals(SyncResource):
    """Evals (blocking)."""

    @operation("evals_run")
    def run(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> EvalRunsStarted:
        """Queue one eval run per call and start grading them asynchronously (`evals.completed` per run)."""
        return self._call(_evals_run(body), idempotency_key, timeout)

    @operation("evals_runs_list")
    def runs_list(self, **params: Any) -> SyncCursorPage[EvalRunView]:
        """The org's eval runs, newest first."""
        return self._page(_evals_runs_list(params))

    @operation("evals_runs_get")
    def runs_get(self, eval_run_id: str, *, timeout: Timeout = None) -> EvalRunView:
        """One eval run with its per-criterion results."""
        return self._call(_evals_runs_get(eval_run_id), timeout=timeout)

    @operation("evals_setups_list")
    def setups_list(self, **params: Any) -> SyncCursorPage[EvalSetupView]:
        """The org's eval setups, newest first, each with its latest version."""
        return self._page(_evals_setups_list(params))

    @operation("evals_setups_create")
    def setups_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> EvalSetupDetail:
        """Create a setup with its version 1 (criteria ids distinct, `400 INVALID_INPUT` otherwise)."""
        return self._call(_evals_setups_create(body), idempotency_key, timeout)

    @operation("evals_setups_delete")
    def setups_delete(self, eval_setup_id: str, *, timeout: Timeout = None) -> EvalSetupDeleted:
        """Delete a setup with its versions; `409 CONFLICT` while any eval run used one of them."""
        return self._call(_evals_setups_delete(eval_setup_id), timeout=timeout)

    @operation("evals_setups_get")
    def setups_get(self, eval_setup_id: str, *, timeout: Timeout = None) -> EvalSetupDetail:
        """One eval setup with every version, newest first."""
        return self._call(_evals_setups_get(eval_setup_id), timeout=timeout)

    @operation("evals_setups_versions_create")
    def setups_versions_create(
        self, eval_setup_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> EvalSetupDetail:
        """Add the next immutable version; earlier versions and their runs stay as they are."""
        return self._call(_evals_setups_versions_create(eval_setup_id, body), idempotency_key, timeout)


class AsyncAnalysisEvals(AsyncResource):
    """Evals (asyncio)."""

    @operation("evals_run")
    async def run(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> EvalRunsStarted:
        """Queue one eval run per call and start grading them asynchronously (`evals.completed` per run)."""
        return await self._call(_evals_run(body), idempotency_key, timeout)

    @operation("evals_runs_list")
    async def runs_list(self, **params: Any) -> AsyncCursorPage[EvalRunView]:
        """The org's eval runs, newest first."""
        return await self._page(_evals_runs_list(params))

    @operation("evals_runs_get")
    async def runs_get(self, eval_run_id: str, *, timeout: Timeout = None) -> EvalRunView:
        """One eval run with its per-criterion results."""
        return await self._call(_evals_runs_get(eval_run_id), timeout=timeout)

    @operation("evals_setups_list")
    async def setups_list(self, **params: Any) -> AsyncCursorPage[EvalSetupView]:
        """The org's eval setups, newest first, each with its latest version."""
        return await self._page(_evals_setups_list(params))

    @operation("evals_setups_create")
    async def setups_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> EvalSetupDetail:
        """Create a setup with its version 1 (criteria ids distinct, `400 INVALID_INPUT` otherwise)."""
        return await self._call(_evals_setups_create(body), idempotency_key, timeout)

    @operation("evals_setups_delete")
    async def setups_delete(self, eval_setup_id: str, *, timeout: Timeout = None) -> EvalSetupDeleted:
        """Delete a setup with its versions; `409 CONFLICT` while any eval run used one of them."""
        return await self._call(_evals_setups_delete(eval_setup_id), timeout=timeout)

    @operation("evals_setups_get")
    async def setups_get(self, eval_setup_id: str, *, timeout: Timeout = None) -> EvalSetupDetail:
        """One eval setup with every version, newest first."""
        return await self._call(_evals_setups_get(eval_setup_id), timeout=timeout)

    @operation("evals_setups_versions_create")
    async def setups_versions_create(
        self, eval_setup_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> EvalSetupDetail:
        """Add the next immutable version; earlier versions and their runs stay as they are."""
        return await self._call(_evals_setups_versions_create(eval_setup_id, body), idempotency_key, timeout)


class Analysis(SyncResource):
    """Post-call analysis (blocking)."""

    @cached_property
    def dispositions(self) -> AnalysisDispositions:
        """Disposition tags."""
        return AnalysisDispositions(self._client)

    @cached_property
    def citation_schemas(self) -> AnalysisCitationSchemas:
        """Citation schemas."""
        return AnalysisCitationSchemas(self._client)

    @cached_property
    def evals(self) -> AnalysisEvals:
        """Eval setups and runs."""
        return AnalysisEvals(self._client)


class AsyncAnalysis(AsyncResource):
    """Post-call analysis (asyncio)."""

    @cached_property
    def dispositions(self) -> AsyncAnalysisDispositions:
        """Disposition tags."""
        return AsyncAnalysisDispositions(self._client)

    @cached_property
    def citation_schemas(self) -> AsyncAnalysisCitationSchemas:
        """Citation schemas."""
        return AsyncAnalysisCitationSchemas(self._client)

    @cached_property
    def evals(self) -> AsyncAnalysisEvals:
        """Eval setups and runs."""
        return AsyncAnalysisEvals(self._client)
