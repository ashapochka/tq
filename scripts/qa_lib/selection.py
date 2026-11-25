"""Choose which QA scenarios to run for a set of changed files."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from qa_lib.transcript import Scenario

SPEC_PATH = re.compile(r"^openspec/(?:specs|changes/[^/]+/specs)/([^/]+)/")


class SelectionError(ValueError):
    """The areas file is malformed."""


@dataclass
class Areas:
    """Which files and spec capabilities belong to which areas (scenario tags)."""

    paths: dict[str, list[str]]
    capabilities: dict[str, list[str]]
    always: list[str]
    widen: dict[str, list[str]]

    @classmethod
    def load(cls, path: Path) -> Areas:
        """Read ``qa/areas.json``.

        Raises:
            SelectionError: If a section is missing or not an object of lists.
        """
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise SelectionError(f"{path}: must be a JSON object")
        paths = _lists(path, data, "paths")
        capabilities = _lists(path, data, "capabilities")
        widen = _lists(path, data, "widen")
        always = data.get("always")
        if not isinstance(always, list):
            raise SelectionError(f"{path}: 'always' must be a list")
        return cls(paths, capabilities, always, widen)


def _lists(path: Path, data: dict[str, object], key: str) -> dict[str, list[str]]:
    """``data[key]`` as an object of lists, or an error naming the file and key."""
    value = data.get(key)
    if not isinstance(value, dict) or not all(isinstance(v, list) for v in value.values()):
        raise SelectionError(f"{path}: '{key}' must be an object of lists")
    return value


@dataclass
class Selection:
    """The chosen scenario IDs, and why."""

    ids: list[str]
    reasons: list[str] = field(default_factory=list)


def _glob(pattern: str) -> re.Pattern[str]:
    """``**`` matches across folders, ``*`` within one, and everything else literally."""
    parts = re.split(r"(\*\*|\*|\?)", pattern)
    text = "".join(
        ".*" if p == "**" else "[^/]*" if p == "*" else "[^/]" if p == "?" else re.escape(p)
        for p in parts
    )
    return re.compile(text)


def select(paths: list[str], scenarios: list[Scenario], areas: Areas) -> Selection:
    """Pick the scenarios whose tags cover the areas the changed files belong to.

    A file that no rule covers selects everything; files that map to no area (tests,
    docs) select only the ``always`` tags. Scenarios keep their file order.
    """
    wanted = set(areas.always)
    reasons = [f"always: {', '.join(areas.always)}"] if areas.always else []
    for path in paths:
        found = _areas_of(path, areas)
        if found is None:
            return Selection(
                [s.id for s in scenarios],
                [f"{path} is not in areas.json: running everything"],
            )
        widened = [tag for area in found for tag in areas.widen.get(area, [])]
        wanted.update(found, widened)
        reasons.append(f"{path} -> {', '.join([*found, *widened]) or 'no area (smoke only)'}")
    ids = [s.id for s in scenarios if wanted & set(s.tags)]
    return Selection(ids, reasons)


def _areas_of(path: str, areas: Areas) -> list[str] | None:
    """The areas of one changed path, or ``None`` if no rule covers it."""
    spec = SPEC_PATH.match(path)
    if spec and spec.group(1) in areas.capabilities:
        return list(areas.capabilities[spec.group(1)])
    matched = [tags for pattern, tags in areas.paths.items() if _glob(pattern).fullmatch(path)]
    if not matched:
        return None
    return sorted({tag for tags in matched for tag in tags})


def git_changed_paths(repo: Path, since: str) -> list[str]:
    """Files changed between ``since`` and the working tree, plus untracked files."""

    def git(*args: str) -> list[str]:
        done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
        return done.stdout.splitlines()

    changed = git("diff", "--name-only", since)
    untracked = git("ls-files", "--others", "--exclude-standard")
    return sorted({*changed, *untracked})
