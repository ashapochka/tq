"""The ``STRUCTURE.md`` checker: what the map leaves out and which described paths are missing.

Two test files use it: ``tests/records/unit/test_structure_map.py`` runs it on samples, and
``tests/shared/unit/test_structure_map_shared.py`` runs it on the real repository.
It imports no script module; the key checks are in ``tests/support/map_key_checks.py``.
Nothing here reads a project file until a test calls a function.
"""

import re
import subprocess
from pathlib import Path

CONTAINERS = (".claude", "docs", "openspec", "qa", "records", "scripts", "src", "tests")
DESCRIBED = re.compile(r"^- `([^`]+)`")
BACKTICKED = re.compile(r"`([^`\n]+)`")


def described_paths(text: str) -> set[str]:
    """The paths the map describes, without a trailing slash."""
    found: set[str] = set()
    for line in text.splitlines():
        match = DESCRIBED.match(line)
        if match:
            found.add(match.group(1).rstrip("/"))
    return found


def named_paths(text: str) -> set[str]:
    """Every backticked value that looks like a path: it has ``/`` or ``.`` and no
    space, ``<``, ``*`` or ``~``. A trailing slash is ignored."""
    found: set[str] = set()
    for value in BACKTICKED.findall(text):
        if ("/" in value or "." in value) and not re.search(r"[ <*~]", value):
            found.add(value.rstrip("/"))
    return found


def required_paths(tracked: list[str]) -> set[str]:
    """Every first component, and the second component inside a container folder."""
    required: set[str] = set()
    for path in tracked:
        parts = path.split("/")
        required.add(parts[0])
        if parts[0] in CONTAINERS and len(parts) > 1:
            required.add("/".join(parts[:2]))
    return required


def structure_problems(text: str, tracked: list[str], root: Path) -> list[str]:
    """Required entries the map leaves out, and described paths that do not exist."""
    described = described_paths(text)
    problems = [f"not described: {path}" for path in sorted(required_paths(tracked) - described)]
    problems += [
        f"path does not exist: {path}"
        for path in sorted(described | named_paths(text))
        if not (root / path).exists()
    ]
    return problems


def tracked_paths(root: Path) -> list[str]:
    """Tracked files plus new files that are not ignored, split on NUL."""
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    return [path for path in result.stdout.split("\0") if path]
