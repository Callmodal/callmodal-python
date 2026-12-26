"""``client.voices``: the voice library, cloning, settings and speech synthesis (specs/26 §2.2; specs/15)."""

from __future__ import annotations

from functools import cached_property
from typing import Any

from callmodal._operations import operation
from callmodal.models import (
    VoiceCloneAccepted,
    VoiceDeleted,
    VoiceEnvelope,
    VoiceList,
    VoiceRated,
    VoiceSampleList,
    VoiceSampleRemoved,
    VoiceSamplesAccepted,
    VoiceSettingsView,
)

from ._base import AUDIO_ACCEPT, AsyncResource, Req, SyncResource, Timeout, binary, fields, model, path
from ._files import FileInputs, file_parts, text_form_fields

__all__ = [
    "AsyncVoiceSamples",
    "AsyncVoiceSettings",
    "AsyncVoices",
    "VoiceSamples",
    "VoiceSettings",
    "Voices",
]


def _voices_samples_list(voice_id: str) -> Req[VoiceSampleList]:
    return Req("GET", path("/v1/voices/{voice_id}/samples", voice_id=voice_id), model(VoiceSampleList))


def _voices_samples_add(voice_id: str, file: FileInputs, values: dict[str, Any]) -> Req[VoiceSamplesAccepted]:
    return Req(
        "POST",
        path("/v1/voices/{voice_id}/samples", voice_id=voice_id),
        model(VoiceSamplesAccepted),
        files=file_parts("files", file, default_name="sample.mp3"),
        data=text_form_fields(values),
    )


def _voices_samples_delete(voice_id: str, sample_id: str) -> Req[VoiceSampleRemoved]:
    return Req(
        "DELETE",
        path("/v1/voices/{voice_id}/samples/{sample_id}", voice_id=voice_id, sample_id=sample_id),
        model(VoiceSampleRemoved),
    )


def _voices_settings_get(voice_id: str) -> Req[VoiceSettingsView]:
    return Req("GET", path("/v1/voices/{voice_id}/settings", voice_id=voice_id), model(VoiceSettingsView))


def _voices_settings_update(voice_id: str, values: dict[str, Any]) -> Req[VoiceSettingsView]:
    return Req(
        "PATCH",
        path("/v1/voices/{voice_id}/settings", voice_id=voice_id),
        model(VoiceSettingsView),
        json=fields(values),
    )


def _voices_list(params: dict[str, Any]) -> Req[VoiceList]:
    return Req("GET", "/v1/voices", model(VoiceList), params=fields(params))


def _voices_clone(file: FileInputs, values: dict[str, Any]) -> Req[VoiceCloneAccepted]:
    return Req(
        "POST",
        "/v1/voices/clone",
        model(VoiceCloneAccepted),
        files=file_parts("files", file, default_name="sample.mp3"),
        data=text_form_fields(values),
    )


def _voices_get(voice_id: str) -> Req[VoiceEnvelope]:
    return Req("GET", path("/v1/voices/{voice_id}", voice_id=voice_id), model(VoiceEnvelope))


def _voices_delete(voice_id: str) -> Req[VoiceDeleted]:
    return Req("DELETE", path("/v1/voices/{voice_id}", voice_id=voice_id), model(VoiceDeleted))


def _voices_rate(voice_id: str, values: dict[str, Any]) -> Req[VoiceRated]:
    return Req(
        "POST", path("/v1/voices/{voice_id}/rate", voice_id=voice_id), model(VoiceRated), json=fields(values)
    )


def _voices_rename(voice_id: str, values: dict[str, Any]) -> Req[VoiceEnvelope]:
    return Req(
        "POST",
        path("/v1/voices/{voice_id}/rename", voice_id=voice_id),
        model(VoiceEnvelope),
        json=fields(values),
    )


def _voices_preview(voice_id: str, values: dict[str, Any]) -> Req[bytes]:
    return Req(
        "POST",
        path("/v1/voices/{voice_id}/sample", voice_id=voice_id),
        binary,
        json=fields(values),
        headers=AUDIO_ACCEPT,
    )


def _tts_speak(values: dict[str, Any]) -> Req[bytes]:
    return Req("POST", "/v1/speak", binary, json=fields(values), headers=AUDIO_ACCEPT)


def _tts_audio_speech(values: dict[str, Any]) -> Req[bytes]:
    return Req("POST", "/v1/audio/speech", binary, json=fields(values), headers=AUDIO_ACCEPT)


class VoiceSamples(SyncResource):
    """Samples of a cloned voice (blocking)."""

    @operation("voices_samples_list")
    def list(self, voice_id: str, *, timeout: Timeout = None) -> VoiceSampleList:
        """The stored samples of one of the org's cloned voices, oldest first."""
        return self._call(_voices_samples_list(voice_id), timeout=timeout)

    @operation("voices_samples_add")
    def add(
        self,
        voice_id: str,
        file: FileInputs,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> VoiceSamplesAccepted:
        """Add 1-25 samples (multipart) to a ready or failed clone; the voice re-clones with its full
        sample set (`processing` until `voice.clone_ready` or `voice.clone_failed`). `files` is one audio
        file or a list (bare bytes are sent as `sample.mp3`); the other fields travel as plain text.
        """
        return self._call(_voices_samples_add(voice_id, file, body), idempotency_key, timeout)

    @operation("voices_samples_delete")
    def delete(self, voice_id: str, sample_id: str, *, timeout: Timeout = None) -> VoiceSampleRemoved:
        """Remove one sample; the voice re-clones with the samples left."""
        return self._call(_voices_samples_delete(voice_id, sample_id), timeout=timeout)


class AsyncVoiceSamples(AsyncResource):
    """Samples of a cloned voice (asyncio)."""

    @operation("voices_samples_list")
    async def list(self, voice_id: str, *, timeout: Timeout = None) -> VoiceSampleList:
        """The stored samples of one of the org's cloned voices, oldest first."""
        return await self._call(_voices_samples_list(voice_id), timeout=timeout)

    @operation("voices_samples_add")
    async def add(
        self,
        voice_id: str,
        file: FileInputs,
        *,
        idempotency_key: str | None = None,
        timeout: Timeout = None,
        **body: Any,
    ) -> VoiceSamplesAccepted:
        """Add 1-25 samples (multipart) to a ready or failed clone; the voice re-clones with its full
        sample set (`processing` until `voice.clone_ready` or `voice.clone_failed`). `files` is one audio
        file or a list (bare bytes are sent as `sample.mp3`); the other fields travel as plain text.
        """
        return await self._call(_voices_samples_add(voice_id, file, body), idempotency_key, timeout)

    @operation("voices_samples_delete")
    async def delete(self, voice_id: str, sample_id: str, *, timeout: Timeout = None) -> VoiceSampleRemoved:
        """Remove one sample; the voice re-clones with the samples left."""
        return await self._call(_voices_samples_delete(voice_id, sample_id), timeout=timeout)


class VoiceSettings(SyncResource):
    """Per-org settings of a voice (blocking)."""

    @operation("voices_settings_get")
    def get(self, voice_id: str, *, timeout: Timeout = None) -> VoiceSettingsView:
        """The org's effective settings of a voice: its override of a platform voice, else the voice's own."""
        return self._call(_voices_settings_get(voice_id), timeout=timeout)

    @operation("voices_settings_update")
    def update(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceSettingsView:
        """Change the sent settings: on the voice for the org's own voices, as the org's override for
        platform voices (the platform voice itself never changes).
        """
        return self._call(_voices_settings_update(voice_id, body), idempotency_key, timeout)


class AsyncVoiceSettings(AsyncResource):
    """Per-org settings of a voice (asyncio)."""

    @operation("voices_settings_get")
    async def get(self, voice_id: str, *, timeout: Timeout = None) -> VoiceSettingsView:
        """The org's effective settings of a voice: its override of a platform voice, else the voice's own."""
        return await self._call(_voices_settings_get(voice_id), timeout=timeout)

    @operation("voices_settings_update")
    async def update(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceSettingsView:
        """Change the sent settings: on the voice for the org's own voices, as the org's override for
        platform voices (the platform voice itself never changes).
        """
        return await self._call(_voices_settings_update(voice_id, body), idempotency_key, timeout)


class Voices(SyncResource):
    """Voices and speech (blocking)."""

    @cached_property
    def samples(self) -> VoiceSamples:
        """``samples`` operations."""
        return VoiceSamples(self._client)

    @cached_property
    def settings(self) -> VoiceSettings:
        """``settings`` operations."""
        return VoiceSettings(self._client)

    @operation("voices_list")
    def list(self, *, timeout: Timeout = None, **params: Any) -> VoiceList:
        """The public platform voices and the org's own voices, newest first."""
        return self._call(_voices_list(params), timeout=timeout)

    @operation("voices_clone")
    def clone(
        self, file: FileInputs, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceCloneAccepted:
        """Instant voice clone from 1-25 audio samples (multipart). The voice is `processing` until the
        clone finishes (`voice.clone_ready` or `voice.clone_failed`); the plan caps the org's clones.
        `files` is one audio file or a list (bare bytes are sent as `sample.mp3`); the other fields travel
        as plain text (`labels` and `language_codes` as JSON).
        """
        return self._call(_voices_clone(file, body), idempotency_key, timeout)

    @operation("voices_get")
    def get(self, voice_id: str, *, timeout: Timeout = None) -> VoiceEnvelope:
        """One voice by uuid or name (the org's own voice before a platform voice of the same name)."""
        return self._call(_voices_get(voice_id), timeout=timeout)

    @operation("voices_delete")
    def delete(self, voice_id: str, *, timeout: Timeout = None) -> VoiceDeleted:
        """Delete one of the org's voices (a clone is deleted at ElevenLabs too); platform voices cannot be
        deleted.
        """
        return self._call(_voices_delete(voice_id), timeout=timeout)

    @operation("voices_rate")
    def rate(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceRated:
        """Rate a voice 1-5 as the signed-in user (or the user who created the API key); rating again
        replaces the rating.
        """
        return self._call(_voices_rate(voice_id, body), idempotency_key, timeout)

    @operation("voices_rename")
    def rename(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceEnvelope:
        """Rename one of the org's voices; platform voices cannot be renamed."""
        return self._call(_voices_rename(voice_id, body), idempotency_key, timeout)

    @operation("voices_preview")
    def preview(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> bytes:
        """Speak up to 300 characters in a voice (mp3 or 8 kHz μ-law). A repeated preview comes from the
        cache; a render bills its characters. 10 previews per minute per org. Returns the audio bytes.
        """
        return self._call(_voices_preview(voice_id, body), idempotency_key, timeout)

    @operation("tts_speak")
    def speak(self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any) -> bytes:
        """Speak up to 5 000 characters in a voice as mp3, 16 kHz WAV or PCM, or 8 kHz μ-law. Every request
        renders and bills its characters (after the pronunciation guide) as `tts_characters`. Returns the
        audio bytes.
        """
        return self._call(_tts_speak(body), idempotency_key, timeout)

    @operation("tts_audio_speech")
    def audio_speech(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> bytes:
        """OpenAI-compatible speech: up to 4 096 characters in a voice as mp3, 24 kHz WAV or PCM, or Ogg
        Opus. `tts-1`/`tts-1-hd` map to ElevenLabs models; `speed` overrides the voice's effective speed.
        Every request renders and bills its characters as `tts_characters`. Returns the audio bytes.
        """
        return self._call(_tts_audio_speech(body), idempotency_key, timeout)


class AsyncVoices(AsyncResource):
    """Voices and speech (asyncio)."""

    @cached_property
    def samples(self) -> AsyncVoiceSamples:
        """``samples`` operations."""
        return AsyncVoiceSamples(self._client)

    @cached_property
    def settings(self) -> AsyncVoiceSettings:
        """``settings`` operations."""
        return AsyncVoiceSettings(self._client)

    @operation("voices_list")
    async def list(self, *, timeout: Timeout = None, **params: Any) -> VoiceList:
        """The public platform voices and the org's own voices, newest first."""
        return await self._call(_voices_list(params), timeout=timeout)

    @operation("voices_clone")
    async def clone(
        self, file: FileInputs, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceCloneAccepted:
        """Instant voice clone from 1-25 audio samples (multipart). The voice is `processing` until the
        clone finishes (`voice.clone_ready` or `voice.clone_failed`); the plan caps the org's clones.
        `files` is one audio file or a list (bare bytes are sent as `sample.mp3`); the other fields travel
        as plain text (`labels` and `language_codes` as JSON).
        """
        return await self._call(_voices_clone(file, body), idempotency_key, timeout)

    @operation("voices_get")
    async def get(self, voice_id: str, *, timeout: Timeout = None) -> VoiceEnvelope:
        """One voice by uuid or name (the org's own voice before a platform voice of the same name)."""
        return await self._call(_voices_get(voice_id), timeout=timeout)

    @operation("voices_delete")
    async def delete(self, voice_id: str, *, timeout: Timeout = None) -> VoiceDeleted:
        """Delete one of the org's voices (a clone is deleted at ElevenLabs too); platform voices cannot be
        deleted.
        """
        return await self._call(_voices_delete(voice_id), timeout=timeout)

    @operation("voices_rate")
    async def rate(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceRated:
        """Rate a voice 1-5 as the signed-in user (or the user who created the API key); rating again
        replaces the rating.
        """
        return await self._call(_voices_rate(voice_id, body), idempotency_key, timeout)

    @operation("voices_rename")
    async def rename(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> VoiceEnvelope:
        """Rename one of the org's voices; platform voices cannot be renamed."""
        return await self._call(_voices_rename(voice_id, body), idempotency_key, timeout)

    @operation("voices_preview")
    async def preview(
        self, voice_id: str, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> bytes:
        """Speak up to 300 characters in a voice (mp3 or 8 kHz μ-law). A repeated preview comes from the
        cache; a render bills its characters. 10 previews per minute per org. Returns the audio bytes.
        """
        return await self._call(_voices_preview(voice_id, body), idempotency_key, timeout)

    @operation("tts_speak")
    async def speak(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> bytes:
        """Speak up to 5 000 characters in a voice as mp3, 16 kHz WAV or PCM, or 8 kHz μ-law. Every request
        renders and bills its characters (after the pronunciation guide) as `tts_characters`. Returns the
        audio bytes.
        """
        return await self._call(_tts_speak(body), idempotency_key, timeout)

    @operation("tts_audio_speech")
    async def audio_speech(
        self, *, idempotency_key: str | None = None, timeout: Timeout = None, **body: Any
    ) -> bytes:
        """OpenAI-compatible speech: up to 4 096 characters in a voice as mp3, 24 kHz WAV or PCM, or Ogg
        Opus. `tts-1`/`tts-1-hd` map to ElevenLabs models; `speed` overrides the voice's effective speed.
        Every request renders and bills its characters as `tts_characters`. Returns the audio bytes.
        """
        return await self._call(_tts_audio_speech(body), idempotency_key, timeout)
