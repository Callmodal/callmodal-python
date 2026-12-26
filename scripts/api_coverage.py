"""API coverage check: the SDK's ``@operation`` methods against the public OpenAPI document (stdlib only).

    python sdks/python/scripts/api_coverage.py               # summary; exit 1 on any gap
    python sdks/python/scripts/api_coverage.py --markdown    # per-tag table plus the gap lists
    python sdks/python/scripts/api_coverage.py --openapi X   # another document

A gap is an operationId without a sync or without an async method, or a decorated method whose operationId the
document does not have. The sources are parsed, not imported; ``tests/test_operation_coverage.py`` proves at
runtime that every method is reachable from both clients.
"""

from __future__ import annotations

import argparse
import ast
import json
import sys
from collections import Counter
from collections.abc import Iterator, Sequence
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parents[1]
RESOURCES_DIR = PACKAGE_DIR / "src" / "callmodal" / "resources"
DEFAULT_OPENAPI = PACKAGE_DIR / "openapi" / "openapi.json"
HTTP_METHODS = frozenset({"get", "post", "put", "patch", "delete"})


def document_operations(path: Path) -> dict[str, str]:
    """``{operationId: first tag}`` of every operation of the document."""
    document = json.loads(path.read_text(encoding="utf-8"))
    return {
        operation["operationId"]: (operation.get("tags") or ["(untagged)"])[0]
        for item in document["paths"].values()
        for method, operation in item.items()
        if method in HTTP_METHODS
    }


def _decorated(tree: ast.Module) -> Iterator[tuple[str, str]]:
    """``(class name, operationId)`` of every method decorated with ``@operation("...")``."""
    for cls in (node for node in tree.body if isinstance(node, ast.ClassDef)):
        for method in cls.body:
            if not isinstance(method, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            for decorator in method.decorator_list:
                if (
                    isinstance(decorator, ast.Call)
                    and isinstance(decorator.func, ast.Name)
                    and decorator.func.id == "operation"
                    and isinstance(decorator.args[0], ast.Constant)
                ):
                    yield cls.name, str(decorator.args[0].value)


def sdk_operations(directory: Path = RESOURCES_DIR) -> tuple[set[str], set[str]]:
    """The operationIds with a sync method and those with an async one (``Async*`` classes)."""
    sync: set[str] = set()
    asynchronous: set[str] = set()
    for source in sorted(directory.glob("*.py")):
        for class_name, operation_id in _decorated(ast.parse(source.read_text(encoding="utf-8"))):
            (asynchronous if class_name.startswith("Async") else sync).add(operation_id)
    return sync, asynchronous


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare the Python SDK with the OpenAPI document.")
    parser.add_argument("--openapi", type=Path, default=DEFAULT_OPENAPI)
    parser.add_argument("--markdown", action="store_true", help="also print a per-tag table")
    args = parser.parse_args(argv)

    operations = document_operations(args.openapi)
    sync, asynchronous = sdk_operations()
    covered = set(operations) & sync & asynchronous
    if args.markdown:
        done = Counter(operations[operation_id] for operation_id in covered)
        print("| Tag | Operations | Covered (sync and async) |\n|---|---:|---:|")
        for tag, total in sorted(Counter(operations.values()).items(), key=lambda row: row[0].lower()):
            print(f"| {tag} | {total} | {done[tag]} |")
        print(f"| **Total** | **{len(operations)}** | **{len(covered)}** |\n")

    gaps = {
        "Missing a sync method": set(operations) - sync,
        "Missing an async method": set(operations) - asynchronous,
        "Registered but not in the document": (sync | asynchronous) - set(operations),
    }
    print(f"Python SDK coverage: {len(covered)}/{len(operations)} operations")
    for label, ids in gaps.items():
        print(f"{label} ({len(ids)}): {', '.join(sorted(ids)) or 'none'}")
    return 1 if any(gaps.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
