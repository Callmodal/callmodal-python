"""Each covered SDK method sends its documented method and path and returns its documented type (specs/26 §8).

The fake API answers every request with the operation's 2xx OpenAPI example, so a method that parses into the
wrong model, reads the wrong envelope or calls the wrong route fails here.
"""

from __future__ import annotations

from typing import Any

import httpx
import pytest
import respx
from sdk_ops import COVERED_TAGS, Operation, bound_operations, example_response, materialize, ops_of_tags

from callmodal import AsyncCallModal, AsyncCursorPage, CallLiveEvent, CallModal, SyncCursorPage, models

# Result types whose schema name does not map to a model by the generic rules below.
SPECIAL_RESULTS: dict[str, tuple[type, ...]] = {
    "cm_api__responses__DataResponse_UsageView___1": (models.CmApiRoutersUsageSchemasUsageView,),
    "cm_api__responses__DataResponse_UsageView___2": (models.CmApiRoutersAnalyticsSchemasUsageView,),
    "DataResponse_Union_SubscriptionView__NoneType__": (models.SubscriptionView,),
    "DataResponse_Union_CheckoutView__SubscriptionView__": (models.CheckoutView, models.SubscriptionView),
}
STREAM_ITEMS: dict[str, type] = {
    "calls_events_stream": CallLiveEvent,
    "events_stream": models.EnvelopeEventWebhook,
}
PDF_URL = "https://files.example/invoices/inv.pdf?X-Amz-Signature=abc"

CSV_FILE = b"phone\n+14155550123\n"
AUDIO = b"ID3\x04\x00fake-mp3"
ORIGIN = "https://shop.example"
OPS = ops_of_tags(COVERED_TAGS)


def _path_value(param: dict[str, Any]) -> Any:
    return 3 if param["schema"].get("type") == "integer" else f"p-{param['name']}"


def _arguments(op: Operation) -> dict[str, Any]:
    arguments = {param["name"]: _path_value(param) for param in op.parameters("path")}
    if "multipart/form-data" in op.request_media_types():
        arguments["file"] = CSV_FILE
    if op.spec.get("security") == [] and op.tag == "Widgets":  # widget visitor operations
        arguments["origin"] = ORIGIN
        if op.path.endswith("/messages"):
            arguments["session_token"] = "wst_visitor"  # noqa: S105 - a fake visitor session
    if op.operation_id == "agent_onboarding_keys_get":
        arguments["poll_secret"] = "ps_agent"  # noqa: S105 - a fake poll secret
    return arguments


def _expected_path(op: Operation) -> str:
    path = op.path
    for param in op.parameters("path"):
        path = path.replace("{" + param["name"] + "}", str(_path_value(param)))
    return path


def _response(op: Operation) -> httpx.Response:
    media = op.media_types()
    if not media:  # the invoice PDF redirect
        return httpx.Response(int(op.success()[0]), headers={"location": PDF_URL})
    if "application/json" in media:
        return httpx.Response(int(op.success()[0]), json=example_response(op))
    kind = media[0]
    if kind.startswith("audio/"):
        return httpx.Response(200, content=AUDIO, headers={"content-type": kind})
    return httpx.Response(200, text=str(example_response(op, kind)), headers={"content-type": kind})


def _answer(op: Operation, request: httpx.Request) -> httpx.Response:
    """The example, except that a follow-up page request (``cursor``) gets an empty last page."""
    if op.operation_id == "calls_list" and "cursor" in request.url.params:
        return httpx.Response(200, json={"calls": [], "count": 0, "next_cursor": None})
    return _response(op)


def _schema_name(op: Operation) -> str:
    schema = op.success()[1]["content"]["application/json"]["schema"]
    return str(schema["$ref"]).rsplit("/", 1)[-1]


def _check_result(op: Operation, result: Any) -> None:
    if not op.media_types():
        assert result == PDF_URL
        return
    if op.operation_id == "calls_list":  # the legacy list iterates the calls of every page
        assert result
        assert all(isinstance(item, models.CallListItem) for item in result)
        return
    if "application/json" not in op.media_types():
        if op.media_types()[0].startswith("audio/"):
            assert result == AUDIO
        elif "text/event-stream" in op.media_types():
            assert result
            assert all(isinstance(item, STREAM_ITEMS[op.operation_id]) for item in result)
        else:
            assert isinstance(result, str)
        return
    name = _schema_name(op)
    if name in SPECIAL_RESULTS:
        assert isinstance(result, SPECIAL_RESULTS[name])
    elif name.startswith("PageResponse_"):
        item_type = getattr(models, name.removeprefix("PageResponse_").removesuffix("_"))
        assert isinstance(result, SyncCursorPage | AsyncCursorPage)
        assert result.data
        assert all(isinstance(item, item_type) for item in result.data)
    elif name.startswith("DataResponse_list_"):
        item_type = getattr(models, name.removeprefix("DataResponse_list_").removesuffix("__"))
        assert isinstance(result, list)
        assert all(isinstance(item, item_type) for item in result)
    elif name.startswith("DataResponse_"):
        assert isinstance(result, getattr(models, name.removeprefix("DataResponse_").removesuffix("_")))
    else:
        assert isinstance(result, getattr(models, name)), type(result)


@pytest.mark.parametrize("flavour", ["sync", "async"])
@pytest.mark.parametrize("operation_id", sorted(OPS))
async def test_operation_route_and_result(
    operation_id: str, flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    op = OPS[operation_id]
    route = api.route().mock(side_effect=lambda request: _answer(op, request))
    method = bound_operations(client if flavour == "sync" else aclient)[operation_id]

    result = await materialize(method(**_arguments(op)))

    request = route.calls.last.request
    assert request.method == op.method
    assert request.url.path == _expected_path(op)
    if op.method == "POST":
        assert request.headers["Idempotency-Key"]
    _check_result(op, result)
