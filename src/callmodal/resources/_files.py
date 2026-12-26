"""Multipart helpers of the upload operations (specs/26 §2.2).

A file argument is raw bytes, a binary file object, a filesystem path, or a ``(filename, content)`` /
``(filename, content, content_type)`` tuple; operations taking several files also accept a list of them.
Without an explicit content type, one is guessed from the filename (``application/octet-stream`` otherwise).

Two encodings exist for the other form fields: the batch CSV forms read every field as a JSON value
(:func:`form_fields`: a label ``"Friday"`` travels as ``"\\"Friday\\""``); the knowledge and voice upload
forms read plain text (:func:`text_form_fields`: strings as they are, booleans as ``true``/``false``,
objects and arrays as JSON).
"""

from __future__ import annotations

import json
import mimetypes
import os
from collections.abc import Mapping
from pathlib import Path
from typing import IO, Any

from ._base import fields

__all__ = [
    "FileContent",
    "FileInput",
    "FileInputs",
    "file_part",
    "file_parts",
    "form_fields",
    "text_form_fields",
]

FileContent = bytes | IO[bytes]
FileInput = FileContent | os.PathLike[str] | tuple[str, FileContent] | tuple[str, FileContent, str]
# One file, or a list of files for the operations whose form field holds several.
FileInputs = FileInput | list[FileInput]

_OCTET_STREAM = "application/octet-stream"


def _guess_type(filename: str) -> str:
    return mimetypes.guess_type(filename)[0] or _OCTET_STREAM


def file_part(
    value: FileInput, *, default_name: str, content_type: str | None = None
) -> tuple[str, Any, str]:
    """The ``(filename, content, content_type)`` triple httpx sends for one file part.

    ``default_name`` names bare bytes and unnamed file objects. A path is read into memory here; pass bytes
    or an open file to control reading yourself.
    """
    if isinstance(value, tuple):
        if len(value) == 3:  # noqa: PLR2004 - (filename, content, content_type)
            return value[0], value[1], value[2]
        return value[0], value[1], content_type or _guess_type(value[0])
    if isinstance(value, os.PathLike):
        source = Path(value)
        return source.name, source.read_bytes(), content_type or _guess_type(source.name)
    name = getattr(value, "name", None)
    filename = Path(name).name if isinstance(name, str) else default_name
    return filename, value, content_type or _guess_type(filename)


def file_parts(field: str, value: FileInputs, *, default_name: str) -> list[tuple[str, tuple[str, Any, str]]]:
    """The ``(field, triple)`` parts of one file or a list of files, all under the form field ``field``."""
    values = value if isinstance(value, list) else [value]
    return [(field, file_part(item, default_name=default_name)) for item in values]


def form_fields(values: Mapping[str, Any]) -> dict[str, str]:
    """Non-``None`` keyword fields, each JSON-encoded, under their wire names."""
    return {key: json.dumps(value) for key, value in fields(values).items() if value is not None}


def _text(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, Mapping | list | tuple):
        return json.dumps(value)
    return str(value)


def text_form_fields(values: Mapping[str, Any]) -> dict[str, str]:
    """Non-``None`` keyword fields as plain text under their wire names (see the module docstring)."""
    return {key: _text(value) for key, value in fields(values).items() if value is not None}
