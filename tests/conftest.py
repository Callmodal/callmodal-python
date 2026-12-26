"""Shared fixtures of the SDK tests: clients whose sleeps are recorded instead of slept."""

from __future__ import annotations

import random
from collections.abc import AsyncIterator, Iterator

import pytest
import respx

from callmodal import AsyncCallModal, CallModal

BASE_URL = "https://api.test"
API_KEY = "cm_test_sdk"


class SleepRecorder:
    """Sync and async sleep stand-ins that only record the requested delays."""

    def __init__(self) -> None:
        self.delays: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.delays.append(seconds)

    async def asleep(self, seconds: float) -> None:
        self.delays.append(seconds)


@pytest.fixture
def sleeps() -> SleepRecorder:
    return SleepRecorder()


@pytest.fixture
def api() -> Iterator[respx.MockRouter]:
    with respx.mock(base_url=BASE_URL, assert_all_called=False) as router:
        yield router


@pytest.fixture
def client(sleeps: SleepRecorder, api: respx.MockRouter) -> Iterator[CallModal]:
    with CallModal(api_key=API_KEY, base_url=BASE_URL, _sleep=sleeps, _rng=random.Random(7)) as sdk:
        yield sdk


@pytest.fixture
async def aclient(sleeps: SleepRecorder, api: respx.MockRouter) -> AsyncIterator[AsyncCallModal]:
    async with AsyncCallModal(
        api_key=API_KEY, base_url=BASE_URL, _sleep=sleeps.asleep, _rng=random.Random(7)
    ) as sdk:
        yield sdk
