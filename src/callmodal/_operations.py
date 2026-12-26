"""The operationId registry behind the SDK coverage contract test (specs/26 §8).

Every resource method carries ``@operation("<operationId>")``. The sync and async twins of one method share an
operationId, so the registry is keyed by ``(operation_id, flavour)`` with flavour ``"sync"`` or ``"async"``
(inferred from whether the function is a coroutine function; a plain method of an async resource that returns
an async iterable passes ``flavour="async"``).
"""

from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import Any, Literal, TypeVar

__all__ = ["OPERATION_ATTRIBUTE", "operation", "operation_of", "registered_operations"]

F = TypeVar("F", bound=Callable[..., Any])
Flavour = Literal["sync", "async"]

OPERATION_ATTRIBUTE = "__cm_operation__"

_REGISTRY: dict[tuple[str, Flavour], str] = {}


def _flavour(func: Callable[..., Any]) -> Flavour:
    if inspect.iscoroutinefunction(func) or inspect.isasyncgenfunction(func):
        return "async"
    return "sync"


def operation(operation_id: str, *, flavour: Flavour | None = None) -> Callable[[F], F]:
    """Mark ``func`` as the SDK method of ``operation_id``.

    A second, different function of the same flavour for one operationId is a ``ValueError``.
    """

    def decorate(func: F) -> F:
        key = (operation_id, flavour if flavour is not None else _flavour(func))
        qualified = f"{func.__module__}.{func.__qualname__}"
        existing = _REGISTRY.get(key)
        if existing is not None and existing != qualified:
            msg = f"operationId {operation_id!r} ({key[1]}) is already bound to {existing}"
            raise ValueError(msg)
        _REGISTRY[key] = qualified
        setattr(func, OPERATION_ATTRIBUTE, operation_id)
        return func

    return decorate


def operation_of(func: Callable[..., Any]) -> str | None:
    """The operationId ``func`` was decorated with, if any."""
    value = getattr(func, OPERATION_ATTRIBUTE, None)
    return value if isinstance(value, str) else None


def registered_operations() -> dict[str, list[str]]:
    """``{operationId: [qualified method names]}`` over both flavours, names sorted."""
    result: dict[str, list[str]] = {}
    for (operation_id, _flavour_name), qualified in _REGISTRY.items():
        result.setdefault(operation_id, []).append(qualified)
    return {key: sorted(names) for key, names in sorted(result.items())}
