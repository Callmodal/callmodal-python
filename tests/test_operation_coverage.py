"""Every operationId of the public OpenAPI document is reachable from both SDK clients (specs/26 §8).

Both directions: each operation of ``paths`` has a method on ``CallModal`` and on ``AsyncCallModal``, and each
operationId the SDK registers exists in the document, bound to exactly one sync and one async method.
"""

from __future__ import annotations

import pytest
from sdk_ops import COVERED_TAGS, bound_operations, openapi, operations, ops_of_tags

from callmodal import AsyncCallModal, CallModal
from callmodal._operations import registered_operations

PUBLIC_OPERATIONS = 340


def _sdk_operations() -> dict[str, list[str]]:
    """The registry restricted to the SDK's own methods (other tests register throwaway functions)."""
    found = {
        key: [name for name in names if name.startswith("callmodal.")]
        for key, names in registered_operations().items()
    }
    return {key: names for key, names in found.items() if names}


def test_every_registered_operation_exists_in_the_public_document() -> None:
    unknown = sorted(set(_sdk_operations()) - set(operations()))

    assert unknown == []


def test_every_public_operation_is_registered() -> None:
    missing = sorted(set(operations()) - set(_sdk_operations()))

    assert missing == []


def test_each_registered_operation_has_one_sync_and_one_async_method() -> None:
    lopsided = {key: names for key, names in _sdk_operations().items() if len(names) != 2}

    assert lopsided == {}


@pytest.mark.parametrize("flavour", ["sync", "async"])
def test_every_public_operation_is_reachable_from_the_client(
    flavour: str, client: CallModal, aclient: AsyncCallModal
) -> None:
    root = client if flavour == "sync" else aclient

    bound = bound_operations(root)

    assert sorted(set(operations()) - set(bound)) == []
    assert set(bound) <= set(operations())


def test_the_covered_tags_are_every_tag_of_the_document() -> None:
    assert {tag["name"] for tag in openapi()["tags"]} >= COVERED_TAGS
    assert len(ops_of_tags(COVERED_TAGS)) == len(operations()) == PUBLIC_OPERATIONS
