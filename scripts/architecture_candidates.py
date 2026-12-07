"""List mechanical candidates for the solution-architect agent to judge.

The ``solution-architect`` agent reviews architecture. This script finds what a
script can: layer edges, modules close to the size limit, long functions,
abstractions, mutable value objects, ``sqlite3`` exception types named in
docstring contracts, decision-log problems, whether the change is structural
enough for a review, and how many archived changes came after the last audit.

Everything printed is a *candidate*: the agent decides. The report has one
``## heading`` per section, then lines (``none`` when empty).

Usage:
    uv run python scripts/architecture_candidates.py [--root DIR] [--since REV] [--no-git] [--mark]

``--since REV`` (default ``HEAD``) compares the working tree, including untracked
files, with that revision for the structural trigger. ``--no-git`` skips it.
``--mark`` records every archived change in ``docs/architecture/.audited``.
"""

import argparse
import subprocess
import sys
from pathlib import Path

import core_path  # noqa: F401 -- puts the team core on sys.path (ADR-39)
from arch_lib import checks, decisions, source, triggers

Changes = list[tuple[str, str]]
DiffLines = dict[str, list[str]]
PyprojectTexts = tuple[str, str]


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout


def _old_pyproject(repo: Path, since: str) -> str:
    try:
        return _git(repo, "show", f"{since}:pyproject.toml")
    except subprocess.CalledProcessError:
        return ""


def git_changes(repo: Path, since: str) -> tuple[Changes, DiffLines, PyprojectTexts]:
    """Read what changed since ``since``: file statuses, changed lines, pyproject texts.

    The changed lines cover ``src`` only. The texts are ``pyproject.toml`` at
    ``since`` and in the working tree (empty when absent), or both empty when
    ``pyproject.toml`` is not among the changes.

    Renames are reported as a removal and an addition. Untracked files under
    ``src`` count as added, with every line added.
    """
    changes: Changes = []
    for line in _git(repo, "diff", "--name-status", "--no-renames", since).splitlines():
        status, _, path = line.partition("\t")
        changes.append((status[0], path))
    diff = triggers.parse_diff(_git(repo, "diff", "-U0", "--no-renames", since, "--", "src"))
    for path in _git(repo, "ls-files", "--others", "--exclude-standard").splitlines():
        changes.append(("A", path))
        if path.startswith("src/") and path.endswith(".py"):
            text = (repo / path).read_text(encoding="utf-8")
            diff[path] = [f"+{line}" for line in text.splitlines()]
    pyproject = ("", "")
    if any(path == "pyproject.toml" for _, path in changes):
        current = repo / "pyproject.toml"
        text = current.read_text(encoding="utf-8") if current.exists() else ""
        pyproject = (_old_pyproject(repo, since), text)
    return sorted(changes, key=lambda change: change[1]), diff, pyproject


def report(root: Path, changes: Changes, diff: DiffLines, pyproject: PyprojectTexts) -> list[str]:
    """Build the whole report as lines of text."""
    modules = source.load_modules(root)
    sections = {
        "layer-edges": checks.layer_edges(modules),
        "size-headroom": checks.size_headroom(modules),
        "long-functions": checks.long_functions(modules),
        "abstractions": checks.abstractions(modules),
        "mutable-values": checks.mutable_values(modules),
        "backend-errors-in-contracts": checks.backend_errors(modules),
        "decisions": decisions.decision_lines(root),
        "structural-trigger": triggers.structural_triggers(changes, diff, pyproject),
        "archives-since-last-audit": [decisions.archives_since_audit(root)],
    }
    out: list[str] = []
    for heading, found in sections.items():
        out += [f"## {heading}", *(found or ["none"]), ""]
    return out


def main(argv: list[str] | None = None) -> int:
    """Print the report, or record the audit marker with ``--mark``."""
    parser = argparse.ArgumentParser(description="List candidates for the solution architect.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--since", default="HEAD", help="revision to compare with (default HEAD)")
    parser.add_argument("--no-git", action="store_true", help="skip the structural trigger")
    parser.add_argument("--mark", action="store_true", help="record all archives as audited")
    args = parser.parse_args(argv)
    if args.mark:
        return decisions.mark(args.root)
    changes: Changes = []
    diff: DiffLines = {}
    pyproject = ("", "")
    if not args.no_git:
        try:
            changes, diff, pyproject = git_changes(args.root, args.since)
        except (subprocess.CalledProcessError, FileNotFoundError) as error:
            print(f"git could not be read ({error}); no structural trigger", file=sys.stderr)
    try:
        lines = report(args.root, changes, diff, pyproject)
    except ValueError as error:  # the map cannot give a records folder
        parser.error(str(error))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
