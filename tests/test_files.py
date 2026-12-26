"""Multipart helpers (specs/26 §2.2): file parts, default names, content types, plain-text form fields."""

from __future__ import annotations

import io
from pathlib import Path

from callmodal.resources._files import file_part, file_parts, form_fields, text_form_fields


def test_text_form_fields_encode_each_kind_as_plain_text() -> None:
    encoded = text_form_fields(
        {
            "name": "Front desk",
            "remove_background_noise": False,
            "count": 3,
            "ratio": 0.5,
            "labels": {"accent": "american"},
            "language_codes": ["en"],
            "description": None,
        }
    )

    assert encoded == {
        "name": "Front desk",
        "remove_background_noise": "false",
        "count": "3",
        "ratio": "0.5",
        "labels": '{"accent": "american"}',
        "language_codes": '["en"]',
    }


def test_json_form_fields_quote_strings() -> None:
    assert form_fields({"label": "Friday", "skip": None}) == {"label": '"Friday"'}


def test_file_parts_of_one_file_and_of_a_list(tmp_path: Path) -> None:
    source = tmp_path / "notes.txt"
    source.write_bytes(b"notes")

    single = file_parts("file", b"raw", default_name="document.txt")
    several = file_parts(
        "files", [source, ("take.mp3", b"ID3"), ("blob", b"x", "audio/ogg")], default_name="s.mp3"
    )

    assert single == [("file", ("document.txt", b"raw", "text/plain"))]
    assert several == [
        ("files", ("notes.txt", b"notes", "text/plain")),
        ("files", ("take.mp3", b"ID3", "audio/mpeg")),
        ("files", ("blob", b"x", "audio/ogg")),
    ]


def test_unknown_extensions_fall_back_to_octet_stream() -> None:
    assert file_part(("data.zzz-unknown", b"x"), default_name="d.txt")[2] == "application/octet-stream"
    assert file_part(io.BytesIO(b"x"), default_name="no-extension")[2] == "application/octet-stream"
