"""Forward-compatible validation of the bodies the API sends.

The API adds fields to its events without a new path version, while the generated webhook models describe
today's document and forbid any other key. An installed SDK must keep reading events that gained a field, so
keys its model does not know are dropped before validation.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from pydantic import BaseModel

__all__ = ["validate_known_fields"]

M = TypeVar("M", bound=BaseModel)


def validate_known_fields(model: type[M], body: Mapping[str, Any]) -> M:
    """``body`` as ``model``, without the top-level keys that are no field of it."""
    known = {field.alias or name for name, field in model.model_fields.items()}
    return model.model_validate({key: value for key, value in body.items() if key in known})
