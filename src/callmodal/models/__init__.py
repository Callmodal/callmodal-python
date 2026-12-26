"""Pydantic v2 models of every schema in the public OpenAPI document (generated, specs/26 §2.1).

Names match ``components.schemas`` of ``openapi/openapi.json``; ``scripts/gen_python_models.sh`` regenerates
``_generated.py`` and the drift test keeps it in step with the document.
"""

from . import _generated
from ._generated import *  # noqa: F403

__all__ = [
    name
    for name, value in vars(_generated).items()
    if not name.startswith("_") and isinstance(value, type) and value.__module__ == _generated.__name__
]
