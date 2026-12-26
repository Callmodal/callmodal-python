"""Release invariants of the package: version, PyPI metadata, examples, the API coverage script."""

from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import callmodal

PACKAGE_DIR = Path(__file__).resolve().parents[1]
PYPROJECT = (PACKAGE_DIR / "pyproject.toml").read_text(encoding="utf-8")
EXAMPLES = sorted((PACKAGE_DIR / "examples").glob("*.py"))
COVERAGE_SCRIPT = PACKAGE_DIR / "scripts" / "api_coverage.py"
OPENAPI = PACKAGE_DIR / "openapi" / "openapi.json"


def _coverage(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, str(COVERAGE_SCRIPT), *args], capture_output=True, text=True, check=False
    )


def test_version_matches_pyproject() -> None:
    declared = re.search(r'^version = "([^"]+)"$', PYPROJECT, re.MULTILINE)

    assert declared is not None
    assert callmodal.__version__ == declared.group(1)


def test_the_readme_is_the_pypi_long_description() -> None:
    assert 'readme = "README.md"' in PYPROJECT
    assert (PACKAGE_DIR / "README.md").read_text(encoding="utf-8").startswith("# callmodal")


def test_the_package_ships_the_typing_marker() -> None:
    assert (PACKAGE_DIR / "src" / "callmodal" / "py.typed").is_file()


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda path: path.name)
def test_every_example_uses_only_public_modules(example: Path) -> None:
    tree = ast.parse(example.read_text(encoding="utf-8"), filename=str(example))
    imported = {
        name.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        for name in node.names
        if node.module == "callmodal"
    }

    assert imported
    assert imported <= set(callmodal.__all__)


def test_the_coverage_script_finds_no_gap() -> None:
    result = _coverage()

    assert result.returncode == 0, result.stdout + result.stderr
    assert re.search(r"Python SDK coverage: (\d+)/\1 operations", result.stdout)


def test_the_coverage_script_reports_an_operation_without_a_method(tmp_path: Path) -> None:
    document = json.loads(OPENAPI.read_text(encoding="utf-8"))
    document["paths"]["/v1/not-in-sdk"] = {"get": {"operationId": "not_in_sdk", "tags": ["Test"]}}
    altered = tmp_path / "openapi.json"
    altered.write_text(json.dumps(document), encoding="utf-8")

    result = _coverage("--openapi", str(altered))

    assert result.returncode == 1
    assert "Missing a sync method (1): not_in_sdk" in result.stdout
    assert "Missing an async method (1): not_in_sdk" in result.stdout
