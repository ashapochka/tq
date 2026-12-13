"""The ops lane's extras for the lane fingerprint (ADR-31, rules 5 and 6).

The devops engineer writes the scripts that check its own run. So ``save ops`` also
records the sha256 of every check input (``checks.sums``, in the ``sha256sum`` format):
the Lead checks it with ``sha256sum -c`` after the run, a tool no maker edits. The ops
lane does not guard the virtual environment's start-up files, which a sync may write; it
records them (``environment.sums``) and reports their changes on lines of their own.

A check script: in the devops engineer's lane, watched at G2.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path

CHECK_INPUTS = (
    "scripts/check_traceability.py",
    "scripts/run_gates.py",
    "scripts/lane_fingerprint.py",
    "scripts/flow.py",
    "scripts/flow_steps.py",
    "scripts/flow_red.py",
    "scripts/flow_qa.py",
    "scripts/lane_ops.py",
    "scripts/gate_sets.py",
    "scripts/core_path.py",
    "scripts/secret_scan.py",
    "scripts/secret_scan_files.py",
    "scripts/team/team_lib/__init__.py",
    "scripts/team/team_lib/repo_map.py",
    "pyproject.toml",
    "uv.lock",
)
START_UP = ("*.pth", "sitecustomize.py", "usercustomize.py")
CHECKS = "checks.sums"
ENVIRONMENT = "environment.sums"
UNREADABLE = "unreadable"


def start_up_paths(project: Path) -> list[str]:
    """Python's start-up files under ``.venv/``, relative to ``project``, sorted."""
    venv = project / ".venv"
    found = {
        path.relative_to(project).as_posix() for pattern in START_UP for path in venv.rglob(pattern)
    }
    return sorted(found)


def sums(paths: Sequence[str], project: Path) -> dict[str, str]:
    """The sha256 of each file; a file that cannot be read gets ``unreadable``."""
    found = {}
    for path in paths:
        try:
            found[path] = hashlib.sha256((project / path).read_bytes()).hexdigest()
        except OSError:
            found[path] = UNREADABLE
    return found


def save_extras(project: Path, folder: Path) -> list[str]:
    """Write ``checks.sums`` and ``environment.sums`` in ``folder``; return the lines to print."""
    checks = folder / CHECKS
    found = sums(CHECK_INPUTS, project)
    for path, digest in found.items():
        if digest == UNREADABLE:  # sha256sum -c would only warn about it (fail safe)
            raise OSError(f"check input {path} cannot be read")
    _write(checks, found)
    _write(folder / ENVIRONMENT, sums(start_up_paths(project), project))
    return [f"saved {len(CHECK_INPUTS)} check inputs in {checks}"]


def environment_lines(project: Path, folder: Path) -> list[str]:
    """The environment-changed lines, or ``[]`` when nothing changed or nothing was saved."""
    saved_file = folder / ENVIRONMENT
    if not saved_file.exists():
        return []
    lines = saved_file.read_text(encoding="utf-8").splitlines()
    pairs = (line.split("  ", 1) for line in lines if "  " in line)  # skip a malformed line
    saved = {path: digest for digest, path in pairs}
    changes = differences(saved, sums(start_up_paths(project), project))
    if not changes:
        return []
    head = "environment changed (not guarded in the ops lane):"
    return [head] + [f"  {kind:<9} {path}" for kind, path in changes]


def differences(saved: Mapping[str, str], now: Mapping[str, str]) -> list[tuple[str, str]]:
    """(kind, path) pairs sorted by path; kind is modified, added or removed."""
    found = []
    for path in sorted(saved.keys() | now.keys()):
        if path not in now:
            found.append(("removed", path))
        elif path not in saved:
            found.append(("added", path))
        elif saved[path] != now[path]:
            found.append(("modified", path))
    return found


def _write(path: Path, found: dict[str, str]) -> None:
    path.write_text("".join(f"{digest}  {name}\n" for name, digest in found.items()), "utf-8")
