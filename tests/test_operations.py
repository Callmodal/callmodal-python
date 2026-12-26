"""The operationId registry behind the coverage contract (specs/26 §8)."""

from __future__ import annotations

import pytest

from callmodal._operations import operation, operation_of, registered_operations


class _Calls:
    @operation("sdk_test_calls_get")
    def get(self, call_id: str) -> str:
        return call_id


class _AsyncCalls:
    @operation("sdk_test_calls_get")
    async def get(self, call_id: str) -> str:
        return call_id


def test_sync_and_async_twins_share_one_operation_id() -> None:
    names = registered_operations()["sdk_test_calls_get"]

    assert names == [f"{__name__}._AsyncCalls.get", f"{__name__}._Calls.get"]
    assert operation_of(_Calls.get) == operation_of(_AsyncCalls.get) == "sdk_test_calls_get"
    assert _Calls().get("c1") == "c1"


def test_undecorated_functions_have_no_operation() -> None:
    def plain() -> None:
        return None

    assert operation_of(plain) is None


def test_a_second_function_for_the_same_operation_and_flavour_is_rejected() -> None:
    def first() -> None:
        return None

    def second() -> None:
        return None

    operation("sdk_test_duplicate")(first)
    with pytest.raises(ValueError, match="already bound"):
        operation("sdk_test_duplicate")(second)


def test_redecorating_the_same_function_is_idempotent() -> None:
    def only() -> None:
        return None

    operation("sdk_test_idempotent")(only)
    operation("sdk_test_idempotent")(only)

    assert registered_operations()["sdk_test_idempotent"] == [f"{__name__}.{only.__qualname__}"]
