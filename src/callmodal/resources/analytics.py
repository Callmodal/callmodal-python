"""``client.analytics``: call and spend analytics over a time window (specs/26 §2.2; specs/22)."""

from __future__ import annotations

from typing import Any

from callmodal._operations import operation
from callmodal.models import (
    AnsweredByView,
    CmApiRoutersAnalyticsSchemasUsageView,
    CostView,
    DispositionsView,
    EndReasonsView,
    EvalsView,
    FunnelView,
    InterruptionsView,
    LatencyView,
    OverviewView,
    VolumeView,
)

from ._base import AsyncResource, Req, SyncResource, Timeout, data, fields

__all__ = ["Analytics", "AsyncAnalytics"]


def _analytics_answered_by(params: dict[str, Any]) -> Req[AnsweredByView]:
    return Req("GET", "/v1/analytics/answered_by", data(AnsweredByView), params=fields(params))


def _analytics_cost(params: dict[str, Any]) -> Req[CostView]:
    return Req("GET", "/v1/analytics/cost", data(CostView), params=fields(params))


def _analytics_dispositions(params: dict[str, Any]) -> Req[DispositionsView]:
    return Req("GET", "/v1/analytics/dispositions", data(DispositionsView), params=fields(params))


def _analytics_end_reasons(params: dict[str, Any]) -> Req[EndReasonsView]:
    return Req("GET", "/v1/analytics/end_reasons", data(EndReasonsView), params=fields(params))


def _analytics_evals(params: dict[str, Any]) -> Req[EvalsView]:
    return Req("GET", "/v1/analytics/evals", data(EvalsView), params=fields(params))


def _analytics_interruptions(params: dict[str, Any]) -> Req[InterruptionsView]:
    return Req("GET", "/v1/analytics/interruptions", data(InterruptionsView), params=fields(params))


def _analytics_latency(params: dict[str, Any]) -> Req[LatencyView]:
    return Req("GET", "/v1/analytics/latency", data(LatencyView), params=fields(params))


def _analytics_overview(params: dict[str, Any]) -> Req[OverviewView]:
    return Req("GET", "/v1/analytics/overview", data(OverviewView), params=fields(params))


def _analytics_pathway_funnel(params: dict[str, Any]) -> Req[FunnelView]:
    return Req("GET", "/v1/analytics/pathway_funnel", data(FunnelView), params=fields(params))


def _analytics_usage(params: dict[str, Any]) -> Req[CmApiRoutersAnalyticsSchemasUsageView]:
    return Req(
        "GET", "/v1/analytics/usage", data(CmApiRoutersAnalyticsSchemasUsageView), params=fields(params)
    )


def _analytics_volume(params: dict[str, Any]) -> Req[VolumeView]:
    return Req("GET", "/v1/analytics/volume", data(VolumeView), params=fields(params))


class Analytics(SyncResource):
    """Analytics (blocking)."""

    @operation("analytics_answered_by")
    def answered_by(self, *, timeout: Timeout = None, **params: Any) -> AnsweredByView:
        """Outbound calls per answered-by result, most first."""
        return self._call(_analytics_answered_by(params), timeout=timeout)

    @operation("analytics_cost")
    def cost(self, *, timeout: Timeout = None, **params: Any) -> CostView:
        """Charged amount and quantity per bucket and meter, with the total."""
        return self._call(_analytics_cost(params), timeout=timeout)

    @operation("analytics_dispositions")
    def dispositions(self, *, timeout: Timeout = None, **params: Any) -> DispositionsView:
        """Calls per disposition tag, most first."""
        return self._call(_analytics_dispositions(params), timeout=timeout)

    @operation("analytics_end_reasons")
    def end_reasons(self, *, timeout: Timeout = None, **params: Any) -> EndReasonsView:
        """Calls per end reason, most first."""
        return self._call(_analytics_end_reasons(params), timeout=timeout)

    @operation("analytics_evals")
    def evals(self, *, timeout: Timeout = None, **params: Any) -> EvalsView:
        """Average overall score and pass rate of the completed eval runs per UTC day."""
        return self._call(_analytics_evals(params), timeout=timeout)

    @operation("analytics_interruptions")
    def interruptions(self, *, timeout: Timeout = None, **params: Any) -> InterruptionsView:
        """Interrupted turns per call per bucket."""
        return self._call(_analytics_interruptions(params), timeout=timeout)

    @operation("analytics_latency")
    def latency(self, *, timeout: Timeout = None, **params: Any) -> LatencyView:
        """Assistant turn latency per bucket: end-to-end p50/p95 and average stage delays."""
        return self._call(_analytics_latency(params), timeout=timeout)

    @operation("analytics_overview")
    def overview(self, *, timeout: Timeout = None, **params: Any) -> OverviewView:
        """Window totals: calls, answered, minutes, avg and median duration, transfers, spend, latency
        p50/p95.
        """
        return self._call(_analytics_overview(params), timeout=timeout)

    @operation("analytics_pathway_funnel")
    def pathway_funnel(self, *, timeout: Timeout = None, **params: Any) -> FunnelView:
        """Calls reaching and assistant visits per node of the pathway's calls in the window, most first."""
        return self._call(_analytics_pathway_funnel(params), timeout=timeout)

    @operation("analytics_usage")
    def usage(self, *, timeout: Timeout = None, **params: Any) -> CmApiRoutersAnalyticsSchemasUsageView:
        """Charged amount and quantity per meter, with the total."""
        return self._call(_analytics_usage(params), timeout=timeout)

    @operation("analytics_volume")
    def volume(self, *, timeout: Timeout = None, **params: Any) -> VolumeView:
        """Calls and connected minutes per bucket and status."""
        return self._call(_analytics_volume(params), timeout=timeout)


class AsyncAnalytics(AsyncResource):
    """Analytics (asyncio)."""

    @operation("analytics_answered_by")
    async def answered_by(self, *, timeout: Timeout = None, **params: Any) -> AnsweredByView:
        """Outbound calls per answered-by result, most first."""
        return await self._call(_analytics_answered_by(params), timeout=timeout)

    @operation("analytics_cost")
    async def cost(self, *, timeout: Timeout = None, **params: Any) -> CostView:
        """Charged amount and quantity per bucket and meter, with the total."""
        return await self._call(_analytics_cost(params), timeout=timeout)

    @operation("analytics_dispositions")
    async def dispositions(self, *, timeout: Timeout = None, **params: Any) -> DispositionsView:
        """Calls per disposition tag, most first."""
        return await self._call(_analytics_dispositions(params), timeout=timeout)

    @operation("analytics_end_reasons")
    async def end_reasons(self, *, timeout: Timeout = None, **params: Any) -> EndReasonsView:
        """Calls per end reason, most first."""
        return await self._call(_analytics_end_reasons(params), timeout=timeout)

    @operation("analytics_evals")
    async def evals(self, *, timeout: Timeout = None, **params: Any) -> EvalsView:
        """Average overall score and pass rate of the completed eval runs per UTC day."""
        return await self._call(_analytics_evals(params), timeout=timeout)

    @operation("analytics_interruptions")
    async def interruptions(self, *, timeout: Timeout = None, **params: Any) -> InterruptionsView:
        """Interrupted turns per call per bucket."""
        return await self._call(_analytics_interruptions(params), timeout=timeout)

    @operation("analytics_latency")
    async def latency(self, *, timeout: Timeout = None, **params: Any) -> LatencyView:
        """Assistant turn latency per bucket: end-to-end p50/p95 and average stage delays."""
        return await self._call(_analytics_latency(params), timeout=timeout)

    @operation("analytics_overview")
    async def overview(self, *, timeout: Timeout = None, **params: Any) -> OverviewView:
        """Window totals: calls, answered, minutes, avg and median duration, transfers, spend, latency
        p50/p95.
        """
        return await self._call(_analytics_overview(params), timeout=timeout)

    @operation("analytics_pathway_funnel")
    async def pathway_funnel(self, *, timeout: Timeout = None, **params: Any) -> FunnelView:
        """Calls reaching and assistant visits per node of the pathway's calls in the window, most first."""
        return await self._call(_analytics_pathway_funnel(params), timeout=timeout)

    @operation("analytics_usage")
    async def usage(self, *, timeout: Timeout = None, **params: Any) -> CmApiRoutersAnalyticsSchemasUsageView:
        """Charged amount and quantity per meter, with the total."""
        return await self._call(_analytics_usage(params), timeout=timeout)

    @operation("analytics_volume")
    async def volume(self, *, timeout: Timeout = None, **params: Any) -> VolumeView:
        """Calls and connected minutes per bucket and status."""
        return await self._call(_analytics_volume(params), timeout=timeout)
