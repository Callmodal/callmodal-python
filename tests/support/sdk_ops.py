"""OpenAPI helpers of the SDK contract tests (specs/26 §8): operations by tag, bound methods, examples."""

from __future__ import annotations

import email.parser
import email.policy
import functools
import inspect
import json
from collections.abc import AsyncIterable, Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel

from callmodal import AsyncCursorPage, SyncCursorPage
from callmodal._operations import operation_of
from callmodal.resources._base import AsyncResource, SyncResource

__all__ = [
    "COVERED_TAGS",
    "OPENAPI_PATH",
    "Operation",
    "Part",
    "bound_operations",
    "example",
    "example_response",
    "fill_nullable",
    "materialize",
    "multipart_parts",
    "openapi",
    "operations",
    "ops_of_tags",
    "root",
]

OPENAPI_PATH = Path(__file__).resolve().parents[2] / "openapi" / "openapi.json"
_HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete"})


@functools.cache
def openapi() -> dict[str, Any]:
    """The committed public OpenAPI document."""
    document: dict[str, Any] = json.loads(OPENAPI_PATH.read_text())
    return document


@dataclass(frozen=True)
class Operation:
    """One operation of the public document."""

    operation_id: str
    method: str
    path: str
    tag: str
    spec: dict[str, Any]

    def parameters(self, location: str) -> list[dict[str, Any]]:
        return [param for param in self.spec.get("parameters", []) if param["in"] == location]

    def success(self) -> tuple[str, dict[str, Any]]:
        """``(status, response object)`` of the first 2xx response (a 3xx for a redirect-only operation)."""
        responses = self.spec["responses"].items()
        return next((code, body) for code, body in sorted(responses) if code.startswith(("2", "3")))

    def media_types(self) -> list[str]:
        return list(self.success()[1].get("content", {}))

    def request_media_types(self) -> list[str]:
        return list(self.spec.get("requestBody", {}).get("content", {}))


@functools.cache
def operations() -> dict[str, Operation]:
    """Every public operation by operationId."""
    found: dict[str, Operation] = {}
    for path, item in openapi()["paths"].items():
        for method, spec in item.items():
            if method in _HTTP_METHODS:
                operation_id = spec["operationId"]
                found[operation_id] = Operation(operation_id, method.upper(), path, spec["tags"][0], spec)
    return found


def ops_of_tags(tags: frozenset[str]) -> dict[str, Operation]:
    """The operations whose first tag is in ``tags``."""
    return {key: op for key, op in operations().items() if op.tag in tags}


# Every tag of the public document: the SDK resources cover the whole of ``paths`` (specs/26 §8).
COVERED_TAGS = frozenset(op.tag for op in operations().values())


def _resources(root: object) -> Iterator[object]:
    """``root`` and every resource reachable through its ``cached_property`` attributes."""
    yield root
    for name, attribute in inspect.getmembers(type(root)):
        if isinstance(attribute, functools.cached_property) and not name.startswith("_"):
            child = getattr(root, name)
            if isinstance(child, SyncResource | AsyncResource):
                yield from _resources(child)


def bound_operations(client: object) -> dict[str, Callable[..., Any]]:
    """``{operationId: bound method}`` reachable from ``client``'s resource attributes."""
    bound: dict[str, Callable[..., Any]] = {}
    for resource in _resources(client):
        if resource is client:
            continue
        for name in dir(type(resource)):
            if name.startswith("_"):
                continue
            method = getattr(resource, name)
            operation_id = operation_of(method) if callable(method) else None
            if operation_id is not None:
                bound[operation_id] = method
    return bound


def _resolve(schema: dict[str, Any]) -> dict[str, Any]:
    while "$ref" in schema:
        schema = openapi()["components"]["schemas"][schema["$ref"].rsplit("/", 1)[-1]]
    branches = [branch for branch in schema.get("anyOf", []) if branch.get("type") != "null"]
    if len(branches) == 1:
        return _resolve(branches[0])
    return schema


def fill_nullable(schema: dict[str, Any], value: Any) -> Any:
    """``value`` with the required keys the published examples omit (nullable ones) set to ``None``.

    The server always sends those keys; the documented examples leave the nulls out.
    """
    resolved = _resolve(schema)
    if isinstance(value, dict) and "properties" in resolved:
        properties: dict[str, Any] = resolved["properties"]
        filled = {key: fill_nullable(properties.get(key, {}), item) for key, item in value.items()}
        for key in resolved.get("required", []):
            filled.setdefault(key, None)
        return filled
    extra = resolved.get("additionalProperties")
    if isinstance(value, dict) and isinstance(extra, dict):
        return {key: fill_nullable(extra, item) for key, item in value.items()}
    if isinstance(value, list) and "items" in resolved:
        return [fill_nullable(resolved["items"], item) for item in value]
    return value


def example_response(op: Operation, media_type: str = "application/json") -> Any:
    """The 2xx example of ``op`` for ``media_type`` (the media example, else the schema's first example)."""
    media = op.success()[1]["content"][media_type]
    schema: dict[str, Any] = media.get("schema", {})
    if "example" in media:
        example = media["example"]
    elif media.get("examples"):
        example = next(iter(media["examples"].values()))["value"]
    else:
        example = _resolve(schema)["examples"][0]
    return fill_nullable(schema, example) if media_type == "application/json" else example


async def materialize(value: Any) -> Any:
    """Await an awaitable, then drain a call list or event stream into a list (cursor pages stay pages)."""
    if inspect.isawaitable(value):
        value = await value
    if isinstance(value, AsyncIterable) and not isinstance(value, AsyncCursorPage):
        return [item async for item in value]
    if isinstance(value, Iterable) and not isinstance(
        value, SyncCursorPage | BaseModel | str | bytes | list | dict
    ):
        return list(value)
    return value


def example(operation_id: str, media_type: str = "application/json") -> Any:
    """The 2xx example of the operation ``operation_id``."""
    return example_response(operations()[operation_id], media_type)


def root(flavour: str, client: object, aclient: object) -> Any:
    """The sync client for ``"sync"``, else the async one (tests parametrized over both flavours)."""
    return client if flavour == "sync" else aclient


@dataclass(frozen=True)
class Part:
    """One part of a multipart request body."""

    name: str
    filename: str | None
    content_type: str
    content: bytes


def multipart_parts(request: httpx.Request) -> list[Part]:
    """The parts of a ``multipart/form-data`` request, in order."""
    header = f"Content-Type: {request.headers['content-type']}\r\n\r\n".encode()
    message = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(header + request.content)
    parts = []
    for part in message.iter_parts():
        payload = part.get_payload(decode=True)
        parts.append(
            Part(
                name=str(part.get_param("name", header="content-disposition")),
                filename=part.get_filename(),
                content_type=part.get_content_type(),
                content=payload if isinstance(payload, bytes) else b"",
            )
        )
    return parts
