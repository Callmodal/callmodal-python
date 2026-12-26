"""``client.voices`` (specs/26 §2.2; specs/09): cloning forms, audio bytes, settings and samples."""

from __future__ import annotations

import io
import json

import pytest
import respx
from sdk_ops import example, materialize, multipart_parts, root

from callmodal import AsyncCallModal, CallModal, models

FLAVOURS = pytest.mark.parametrize("flavour", ["sync", "async"])
MP3 = b"ID3\x04\x00\x00audio"


@FLAVOURS
async def test_clone_sends_files_and_plain_text_fields(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.post("/v1/voices/clone").respond(200, json=example("voices_clone"))

    result = await materialize(
        root(flavour, client, aclient).voices.clone(
            [("one.wav", b"RIFF"), io.BytesIO(MP3)],
            name="Front desk",
            labels={"accent": "american"},
            language_codes=["en", "es"],
            remove_background_noise=True,
        )
    )

    assert isinstance(result, models.VoiceCloneAccepted)
    parts = multipart_parts(route.calls.last.request)
    assert [(part.name, part.filename, part.content) for part in parts if part.filename] == [
        ("files", "one.wav", b"RIFF"),
        ("files", "sample.mp3", MP3),
    ]
    assert {part.name: part.content.decode() for part in parts if not part.filename} == {
        "name": "Front desk",
        "labels": '{"accent": "american"}',
        "language_codes": '["en", "es"]',
        "remove_background_noise": "true",
    }


@FLAVOURS
async def test_samples_add_and_delete(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    add = api.post("/v1/voices/vc-1/samples").respond(200, json=example("voices_samples_add"))
    delete = api.delete("/v1/voices/vc-1/samples/sm-2").respond(200, json=example("voices_samples_delete"))
    samples = root(flavour, client, aclient).voices.samples

    added = await materialize(samples.add("vc-1", ("three.mp3", MP3), remove_background_noise=False))
    removed = await materialize(samples.delete("vc-1", "sm-2"))

    assert isinstance(added, models.VoiceSamplesAccepted)
    assert isinstance(removed, models.VoiceSampleRemoved)
    parts = multipart_parts(add.calls.last.request)
    assert [(part.name, part.filename, part.content_type) for part in parts if part.filename] == [
        ("files", "three.mp3", "audio/mpeg")
    ]
    assert [(part.name, part.content) for part in parts if not part.filename] == [
        ("remove_background_noise", b"false")
    ]
    assert delete.called


@FLAVOURS
@pytest.mark.parametrize(
    "case",
    [
        ("preview", "/v1/voices/vc-1/sample", {"voice_id": "vc-1", "text": "Hello", "output_format": "mp3"}),
        ("speak", "/v1/speak", {"text": "Hello", "voice": "vc-1"}),
        ("audio_speech", "/v1/audio/speech", {"input": "Hello", "voice": "alloy", "response_format": "wav"}),
    ],
)
async def test_audio_operations_return_the_exact_bytes(
    flavour: str,
    case: tuple[str, str, dict[str, str]],
    client: CallModal,
    aclient: AsyncCallModal,
    api: respx.MockRouter,
) -> None:
    method, route_path, arguments = case
    route = api.post(route_path).respond(200, content=MP3, headers={"content-type": "audio/mpeg"})

    audio = await materialize(getattr(root(flavour, client, aclient).voices, method)(**arguments))

    request = route.calls.last.request
    assert audio == MP3
    assert request.headers["Accept"] == "*/*"
    assert json.loads(request.content) == {
        key: value for key, value in arguments.items() if key != "voice_id"
    }


@FLAVOURS
async def test_settings_update_is_a_patch(
    flavour: str, client: CallModal, aclient: AsyncCallModal, api: respx.MockRouter
) -> None:
    route = api.patch("/v1/voices/vc-1/settings").respond(200, json=example("voices_settings_update"))
    api.get("/v1/voices/vc-1/settings").respond(200, json=example("voices_settings_get"))
    settings = root(flavour, client, aclient).voices.settings

    updated = await materialize(settings.update("vc-1", stability=0.4, speed=None))
    current = await materialize(settings.get("vc-1"))

    assert isinstance(updated, models.VoiceSettingsView)
    assert isinstance(current, models.VoiceSettingsView)
    assert json.loads(route.calls.last.request.content) == {"stability": 0.4, "speed": None}
