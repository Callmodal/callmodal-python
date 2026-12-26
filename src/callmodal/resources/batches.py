"""``client.batches``: v1 and v2 batch campaigns, CSV uploads, logs (specs/26 §2.2; specs/11)."""

from __future__ import annotations

from typing import Any

from callmodal._operations import operation
from callmodal.models import (
    BatchCreateResponse,
    BatchCsvPreviewResponse,
    BatchDetailResponse,
    BatchListResponse,
    BatchLogsResponse,
    BatchStopResponse,
    BatchValidateResponse,
    CallListResponse,
)

from ._base import AsyncResource, Req, SyncResource, Timeout, fields, model, optional_body, path
from ._files import FileInput, file_part, form_fields

__all__ = ["AsyncBatches", "Batches"]


def _batches_v1_create(values: dict[str, Any]) -> Req[BatchCreateResponse]:
    return Req("POST", "/v1/batches", model(BatchCreateResponse), json=fields(values))


def _batches_v1_get(batch_id: str) -> Req[BatchDetailResponse]:
    return Req("GET", path("/v1/batches/{batch_id}", batch_id=batch_id), model(BatchDetailResponse))


def _batches_v1_stop(batch_id: str, values: dict[str, Any]) -> Req[BatchStopResponse]:
    return Req(
        "POST",
        path("/v1/batches/{batch_id}/stop", batch_id=batch_id),
        model(BatchStopResponse),
        json=optional_body(values),
    )


def _batches_create(values: dict[str, Any]) -> Req[BatchCreateResponse]:
    return Req("POST", "/v2/batches/create", model(BatchCreateResponse), json=fields(values))


def _batches_csv(file: FileInput, values: dict[str, Any]) -> Req[BatchCreateResponse]:
    return Req(
        "POST",
        "/v2/batches/csv",
        model(BatchCreateResponse),
        files={"file": file_part(file, default_name="batch.csv", content_type="text/csv")},
        data=form_fields(values),
    )


def _batches_csv_preview(file: FileInput, values: dict[str, Any]) -> Req[BatchCsvPreviewResponse]:
    return Req(
        "POST",
        "/v2/batches/csv/preview",
        model(BatchCsvPreviewResponse),
        files={"file": file_part(file, default_name="batch.csv", content_type="text/csv")},
        data=form_fields(values),
    )


def _batches_list(params: dict[str, Any]) -> Req[BatchListResponse]:
    return Req("GET", "/v2/batches/list", model(BatchListResponse), params=fields(params))


def _batches_validate(values: dict[str, Any]) -> Req[BatchValidateResponse]:
    return Req("POST", "/v2/batches/validate", model(BatchValidateResponse), json=fields(values))


def _batches_get(batch_id: str) -> Req[BatchDetailResponse]:
    return Req("GET", path("/v2/batches/{batch_id}", batch_id=batch_id), model(BatchDetailResponse))


def _batches_calls(batch_id: str, params: dict[str, Any]) -> Req[CallListResponse]:
    return Req(
        "GET",
        path("/v2/batches/{batch_id}/calls", batch_id=batch_id),
        model(CallListResponse),
        params=fields(params),
    )


def _batches_logs(batch_id: str, params: dict[str, Any]) -> Req[BatchLogsResponse]:
    return Req(
        "GET",
        path("/v2/batches/{batch_id}/logs", batch_id=batch_id),
        model(BatchLogsResponse),
        params=fields(params),
    )


def _batches_stop(batch_id: str, values: dict[str, Any]) -> Req[BatchStopResponse]:
    return Req(
        "POST",
        path("/v2/batches/{batch_id}/stop", batch_id=batch_id),
        model(BatchStopResponse),
        json=optional_body(values),
    )


class Batches(SyncResource):
    """Batch campaigns (blocking)."""

    @operation("batches_v1_create")
    def v1_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCreateResponse:
        """Create a batch from the v1 body: `base_prompt` is every call's task, each `call_data` entry
        is a call (`phone_number` plus variables in `request_data`), `campaign_id` lands in each call's
        metadata.
        """
        return self._call(_batches_v1_create(body), idempotency_key, timeout)

    @operation("batches_v1_get")
    def v1_get(self, batch_id: str, *, timeout: Timeout = None) -> BatchDetailResponse:
        """One batch with its settings and analysis (the `GET /v2/batches/{batch_id}` answer)."""
        return self._call(_batches_v1_get(batch_id), timeout=timeout)

    @operation("batches_v1_stop")
    def v1_stop(
        self, batch_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchStopResponse:
        """Stop a batch (the `POST /v2/batches/{batch_id}/stop` behaviour)."""
        return self._call(_batches_v1_stop(batch_id, body), idempotency_key, timeout)

    @operation("batches_create")
    def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCreateResponse:
        """Create a batch of 1-100 000 calls sharing `global` parameters, an optional schedule and a
        status webhook; `test_mode` validates every item and completes the batch without dialing.
        """
        return self._call(_batches_create(body), idempotency_key, timeout)

    @operation("batches_csv")
    def csv(
        self, file: FileInput, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCreateResponse:
        """Create a batch from a CSV (multipart `file`, `mapping` naming each field's column, and the
        other create fields as JSON values); errors name CSV rows (`row 42: phone_number`, the header is
        row 1).
        """
        return self._call(_batches_csv(file, body), idempotency_key, timeout)

    @operation("batches_csv_preview")
    def csv_preview(
        self, file: FileInput, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCsvPreviewResponse:
        """Read a CSV's header, delimiter and row count; with `mapping`, convert the first 20 rows and
        list their errors.
        """
        return self._call(_batches_csv_preview(file, body), idempotency_key, timeout)

    @operation("batches_list")
    def list(self, *, timeout: Timeout = None, **params: Any) -> BatchListResponse:
        """List the org's batches, newest first, with their counters and cursor paging."""
        return self._call(_batches_list(params), timeout=timeout)

    @operation("batches_validate")
    def validate(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchValidateResponse:
        """Dry-run a create body: judge the first 10 000 call objects like the validation phase (E.164,
        dedupe, DNC, blocked prefixes, international policy, Send Call rules) and estimate the credit;
        nothing is stored.
        """
        return self._call(_batches_validate(body), idempotency_key, timeout)

    @operation("batches_get")
    def get(self, batch_id: str, *, timeout: Timeout = None) -> BatchDetailResponse:
        """One batch with its settings and the analysis of its calls (cached 30 s)."""
        return self._call(_batches_get(batch_id), timeout=timeout)

    @operation("batches_calls")
    def calls(self, batch_id: str, *, timeout: Timeout = None, **params: Any) -> CallListResponse:
        """The batch's calls in the calls list form (no transcripts), with the calls list filters."""
        return self._call(_batches_calls(batch_id, params), timeout=timeout)

    @operation("batches_logs")
    def logs(self, batch_id: str, *, timeout: Timeout = None, **params: Any) -> BatchLogsResponse:
        """The batch's items in ordinal order with their last call, optionally of one status."""
        return self._call(_batches_logs(batch_id, params), timeout=timeout)

    @operation("batches_stop")
    def stop(
        self, batch_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchStopResponse:
        """Stop a batch: pending items are canceled; calls in flight finish unless `hangup_active` is true."""
        return self._call(_batches_stop(batch_id, body), idempotency_key, timeout)


class AsyncBatches(AsyncResource):
    """Batch campaigns (asyncio)."""

    @operation("batches_v1_create")
    async def v1_create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCreateResponse:
        """Create a batch from the v1 body: `base_prompt` is every call's task, each `call_data` entry
        is a call (`phone_number` plus variables in `request_data`), `campaign_id` lands in each call's
        metadata.
        """
        return await self._call(_batches_v1_create(body), idempotency_key, timeout)

    @operation("batches_v1_get")
    async def v1_get(self, batch_id: str, *, timeout: Timeout = None) -> BatchDetailResponse:
        """One batch with its settings and analysis (the `GET /v2/batches/{batch_id}` answer)."""
        return await self._call(_batches_v1_get(batch_id), timeout=timeout)

    @operation("batches_v1_stop")
    async def v1_stop(
        self, batch_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchStopResponse:
        """Stop a batch (the `POST /v2/batches/{batch_id}/stop` behaviour)."""
        return await self._call(_batches_v1_stop(batch_id, body), idempotency_key, timeout)

    @operation("batches_create")
    async def create(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCreateResponse:
        """Create a batch of 1-100 000 calls sharing `global` parameters, an optional schedule and a
        status webhook; `test_mode` validates every item and completes the batch without dialing.
        """
        return await self._call(_batches_create(body), idempotency_key, timeout)

    @operation("batches_csv")
    async def csv(
        self, file: FileInput, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCreateResponse:
        """Create a batch from a CSV (multipart `file`, `mapping` naming each field's column, and the
        other create fields as JSON values); errors name CSV rows (`row 42: phone_number`, the header is
        row 1).
        """
        return await self._call(_batches_csv(file, body), idempotency_key, timeout)

    @operation("batches_csv_preview")
    async def csv_preview(
        self, file: FileInput, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchCsvPreviewResponse:
        """Read a CSV's header, delimiter and row count; with `mapping`, convert the first 20 rows and
        list their errors.
        """
        return await self._call(_batches_csv_preview(file, body), idempotency_key, timeout)

    @operation("batches_list")
    async def list(self, *, timeout: Timeout = None, **params: Any) -> BatchListResponse:
        """List the org's batches, newest first, with their counters and cursor paging."""
        return await self._call(_batches_list(params), timeout=timeout)

    @operation("batches_validate")
    async def validate(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchValidateResponse:
        """Dry-run a create body: judge the first 10 000 call objects like the validation phase (E.164,
        dedupe, DNC, blocked prefixes, international policy, Send Call rules) and estimate the credit;
        nothing is stored.
        """
        return await self._call(_batches_validate(body), idempotency_key, timeout)

    @operation("batches_get")
    async def get(self, batch_id: str, *, timeout: Timeout = None) -> BatchDetailResponse:
        """One batch with its settings and the analysis of its calls (cached 30 s)."""
        return await self._call(_batches_get(batch_id), timeout=timeout)

    @operation("batches_calls")
    async def calls(self, batch_id: str, *, timeout: Timeout = None, **params: Any) -> CallListResponse:
        """The batch's calls in the calls list form (no transcripts), with the calls list filters."""
        return await self._call(_batches_calls(batch_id, params), timeout=timeout)

    @operation("batches_logs")
    async def logs(self, batch_id: str, *, timeout: Timeout = None, **params: Any) -> BatchLogsResponse:
        """The batch's items in ordinal order with their last call, optionally of one status."""
        return await self._call(_batches_logs(batch_id, params), timeout=timeout)

    @operation("batches_stop")
    async def stop(
        self, batch_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> BatchStopResponse:
        """Stop a batch: pending items are canceled; calls in flight finish unless `hangup_active` is true."""
        return await self._call(_batches_stop(batch_id, body), idempotency_key, timeout)
