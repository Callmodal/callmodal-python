"""CallModal Python SDK (specs/26 §2): sync and async clients, typed errors, models, webhook helpers."""

from . import models, resources, webhooks
from ._client import AsyncCallModal, CallModal
from ._errors import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    CallModalError,
    ConflictError,
    InsufficientCreditsError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    WebhookVerificationError,
)
from ._pagination import AsyncCallList, AsyncCursorPage, SyncCallList, SyncCursorPage
from ._streaming import AsyncCallEventStream, CallEventStream, CallLiveEvent, ServerSentEvent
from ._version import __version__

__all__ = [
    "APIConnectionError",
    "APIStatusError",
    "APITimeoutError",
    "AsyncCallEventStream",
    "AsyncCallList",
    "AsyncCallModal",
    "AsyncCursorPage",
    "AuthenticationError",
    "BadRequestError",
    "CallEventStream",
    "CallLiveEvent",
    "CallModal",
    "CallModalError",
    "ConflictError",
    "InsufficientCreditsError",
    "InternalServerError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "ServerSentEvent",
    "SyncCallList",
    "SyncCursorPage",
    "WebhookVerificationError",
    "__version__",
    "models",
    "resources",
    "webhooks",
]
