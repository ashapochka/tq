"""Choose which QA scenarios to run for a set of changed files."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from qa_lib.model import Scenario
from qa_lib.slow_set import slow_set, split_slow

SPEC_PATH = re.compile(r"^openspec/(?:specs|changes/[^/]+/specs)/([^/]+)/")
UNMAPPED = "{} is not in areas.json: running everything"


class SelectionError(ValueError):
    """The areas file is malformed, or git could not list the changed files."""


@dataclass
class Areas:
    """Which files and spec capabilities belong to which areas (scenario tags)."""

    paths: dict[str, list[str]]
    capabilities: dict[str, list[str]]
    always: list[str]
    widen: dict[str, list[str]]
    slow: list[str] = field(default_factory=list)  # areas whose scenarios wait on the real clock

    @classmethod
    def load(cls, path: Path) -> Areas:
        """Read ``qa/areas.json``.

        Raises:
            SelectionError: If a section is missing or has the wrong shape.
        """
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise SelectionError(f"{path}: not valid JSON: {error}") from error
        if not isinstance(data, dict):
            raise SelectionError(f"{path}: must be a JSON object")
        paths = _lists(path, data, "paths")
        capabilities = _lists(path, data, "capabilities")
        widen = _lists(path, data, "widen")
        always = data.get("always")
        if not isinstance(always, list):
            raise SelectionError(f"{path}: 'always' must be a list")
        slow = data.get("slow", [])
        if not isinstance(slow, list):
            raise SelectionError(f"{path}: 'slow' must be a list")
        return cls(paths, capabilities, always, widen, slow)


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

    A file no rule covers selects everything; files with no area select only ``always``.
    A slow scenario needs one of its slow areas wanted; the reasons name those left out.
    """
    found = _wanted(paths, areas)
    if isinstance(found, str):
        return Selection([s.id for s in scenarios], [UNMAPPED.format(found)])
    wanted, reasons = found
    run, left = split_slow(scenarios, areas, wanted)
    ids: list[str] = []
    for scenario in scenarios:
        if scenario.id in run or (scenario.id not in left and wanted & set(scenario.tags)):
            ids.append(scenario.id)
    if left:
        reasons.append(_left_out(left, areas))
    return Selection(ids, reasons)


def select_pack(paths: list[str], scenarios: list[Scenario], areas: Areas) -> Selection:
    """Pick every scenario outside the slow set, and the slow ones the changed files select."""
    slow = slow_set(scenarios, areas)
    reasons = ["every scenario outside the slow set"]
    found = _wanted(paths, areas)
    if isinstance(found, str):
        reasons += [UNMAPPED.format(found)] if slow else []
        return Selection([s.id for s in scenarios], reasons)
    wanted, _ = found
    run, left = split_slow(scenarios, areas, wanted)
    if run:
        areas_run = ", ".join(area for area in areas.slow if area in wanted)
        reasons.append(f"slow set run: {', '.join(run)} (a change selects {areas_run})")
    if left:
        reasons.append(_left_out(left, areas))
    return Selection([s.id for s in scenarios if s.id not in slow or s.id in run], reasons)


def _wanted(paths: list[str], areas: Areas) -> tuple[set[str], list[str]] | str:
    """The wanted areas and the reason for each path, or the first path no rule covers."""
    wanted = set(areas.always)
    reasons = [f"always: {', '.join(areas.always)}"] if areas.always else []
    for path in paths:
        found = _areas_of(path, areas)
        if found is None:
            return path
        widened = [tag for area in found for tag in areas.widen.get(area, [])]
        wanted.update(found, widened)
        reasons.append(f"{path} -> {', '.join([*found, *widened]) or 'no area (smoke only)'}")
    return wanted, reasons


def _left_out(left: list[str], areas: Areas) -> str:
    return f"slow set left out: {', '.join(left)} (no change selects {', '.join(areas.slow)})"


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
    """Files changed between ``since`` and the working tree, plus untracked files.

    Raises:
        SelectionError: If a git command fails (for example an unknown revision).
    """

    def git(*args: str) -> list[str]:
        try:
            done = subprocess.run(
                ["git", *args], cwd=repo, capture_output=True, text=True, check=True
            )
        except subprocess.CalledProcessError as error:
            raise SelectionError(f"git {' '.join(args)}: {error.stderr.strip()}") from error
        return done.stdout.splitlines()

    changed = git("diff", "--name-only", since, "--")
    untracked = git("ls-files", "--others", "--exclude-standard")
    return sorted({*changed, *untracked})
