"""Retries, backoff, and request headers shared by the sync and async clients (specs/26 §2.2).

Retried: connection errors and timeouts, 408, 409 with code ``IDEMPOTENCY_IN_PROGRESS``, 429 (honouring
``Retry-After`` up to 60 s), 500, 502, 503, 504. Backoff is ``0.5 s x 2^n`` with full jitter, capped at 8 s.
"""

from __future__ import annotations

import math
import platform
import random
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

from ._version import __version__

__all__ = [
    "IDEMPOTENCY_IN_PROGRESS",
    "RETRYABLE_STATUSES",
    "RetryPolicy",
    "backoff_delay",
    "build_headers",
    "retry_after_seconds",
    "retry_delay",
    "should_retry",
    "unwrap_envelope",
    "user_agent",
]

IDEMPOTENCY_IN_PROGRESS = "IDEMPOTENCY_IN_PROGRESS"
RETRYABLE_STATUSES = frozenset({408, 429, 500, 502, 503, 504})
_CONFLICT = 409
# A longer (or non-finite) Retry-After falls back to the backoff, as in the TypeScript SDK (specs/26 §3).
MAX_RETRY_AFTER_SECONDS = 60.0


@dataclass(frozen=True)
class RetryPolicy:
    """How many retries follow the first attempt and the exponential backoff bounds in seconds."""

    max_retries: int = 2
    base: float = 0.5
    cap: float = 8.0


def backoff_delay(attempt: int, rng: random.Random, policy: RetryPolicy) -> float:
    """Full-jitter delay before retry ``attempt`` (0-based): uniform in ``[0, min(cap, base * 2**n)]``."""
    return rng.uniform(0.0, min(policy.cap, policy.base * 2**attempt))


def retry_after_seconds(headers: Mapping[str, str], *, now: datetime | None = None) -> float | None:
    """Seconds requested by ``Retry-After`` (seconds or an HTTP-date); ``None`` when absent or invalid."""
    value = next((v for k, v in headers.items() if k.lower() == "retry-after"), None)
    if value is None:
        return None
    value = value.strip()
    try:
        seconds = float(value)
    except ValueError:
        pass
    else:
        return max(0.0, seconds) if math.isfinite(seconds) else None
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    current = now if now is not None else datetime.now(timezone.utc)
    return max(0.0, (when - current).total_seconds())


def should_retry(status: int, code: str | None) -> bool:
    """Whether a response with ``status`` (and error ``code``) is retried."""
    if status == _CONFLICT:
        return code == IDEMPOTENCY_IN_PROGRESS
    return status in RETRYABLE_STATUSES


def retry_delay(
    attempt: int, headers: Mapping[str, str] | None, rng: random.Random, policy: RetryPolicy
) -> float:
    """``Retry-After`` when the response carries one of at most 60 s, else the jittered backoff."""
    if headers is not None:
        requested = retry_after_seconds(headers)
        if requested is not None and requested <= MAX_RETRY_AFTER_SECONDS:
            return requested
    return backoff_delay(attempt, rng, policy)


def user_agent() -> str:
    """``callmodal-python/<sdk version> python/<major.minor.micro>``."""
    return f"callmodal-python/{__version__} python/{platform.python_version()}"


def build_headers(api_key: str, org_id: str | None, extra: Mapping[str, str] | None = None) -> dict[str, str]:
    """Default headers of every request; ``extra`` wins on conflicts."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": user_agent(),
        "Accept": "application/json",
    }
    if org_id:
        headers["X-CM-Org-Id"] = org_id
    if extra:
        headers.update(extra)
    return headers


_ENVELOPE_KEYS = frozenset({"data", "errors", "pagination", "meta", "request_id"})


def unwrap_envelope(body: Any) -> Any:
    """``body["data"]`` of an envelope response (specs/31 §1); any other body unchanged."""
    if isinstance(body, dict) and "data" in body and set(body) <= _ENVELOPE_KEYS:
        return body["data"]
    return body
