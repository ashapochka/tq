"""List mechanical candidates for the spec reviewer to judge.

The ``spec-reviewer`` agent reads specs for quality. This script finds what a
script can: scenarios whose outcome only says something is absent, words that
point at implementation, requirements without a failure scenario, competing
terms, sizes, and how many archived changes came after the last full review.

Everything printed is a *candidate*: each heuristic has legitimate matches, and
the agent decides. The report has one ``## heading`` per heuristic, then lines
(``none`` when empty).

Usage:
    uv run python scripts/spec_review_candidates.py [--root DIR] [--change NAME] [--mark]

``--change NAME`` looks only at that change's delta specs instead of the main
specs. ``--mark`` records every archived change in ``openspec/.spec-review``.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIREMENT = re.compile(r"^###\s+Requirement:")
SCENARIO = re.compile(r"^####\s+Scenario:")
OUTCOME = re.compile(r"^- \*\*(THEN|AND)\*\*\s*(.*)$")
NEGATION = re.compile(r"\b(no|not|never|nothing|unchanged|without|none)\b|n't", re.IGNORECASE)
FAILURE = re.compile(
    r"\b(error|refus\w*|reject\w*|invalid|fail\w*)\b|exits? with (status [1-9]|a non-zero status)",
    re.IGNORECASE,
)
QUOTED = re.compile(r'"[^"]*"|`[^`]*`')
IMPLEMENTATION = re.compile(
    r"\b(sqlite|sql|schema|class|function|module|argparse|json)\b|\.py\b|\b[a-z]+_[a-z_]+\b",
    re.IGNORECASE,
)
TERMS = ("due time", "due date", "deadline")
MARKER = Path("openspec") / ".spec-review"


def spec_files(root: Path, change: str | None) -> list[Path]:
    """Choose the specs to read: the main specs, or one change's delta specs."""
    if change:
        return sorted((root / "openspec" / "changes" / change).glob("specs/**/spec.md"))
    return sorted((root / "openspec" / "specs").glob("**/spec.md"))


def scenarios(lines: list[str]) -> list[tuple[int, list[str]]]:
    """Return ``(line number, outcome texts)`` for each scenario.

    Outcome texts are the THEN line and the AND lines that follow it; AND lines
    after GIVEN or WHEN are conditions, not outcomes.
    """
    found: list[tuple[int, list[str]]] = []
    seen_then = False
    for number, line in enumerate(lines, 1):
        if SCENARIO.match(line):
            found.append((number, []))
            seen_then = False
            continue
        match = OUTCOME.match(line)
        if found and match:
            seen_then = seen_then or match.group(1) == "THEN"
            if seen_then:
                found[-1][1].append(match.group(2))
    return found


def is_negative(text: str) -> bool:
    """Tell whether an outcome says something is absent, ignoring quoted text.

    Quoted and backticked text is a title or a command, not the outcome: the
    apostrophe in ``"don't forget milk"`` is not a negation.
    """
    return bool(NEGATION.search(QUOTED.sub("", text)))


def negative_only(rel: str, lines: list[str]) -> list[str]:
    """List scenarios whose every outcome line says something is absent."""
    return [
        f"{rel}:{number}  {lines[number - 1].strip()}"
        for number, outcomes in scenarios(lines)
        if outcomes and all(is_negative(text) for text in outcomes)
    ]


def implementation_terms(rel: str, lines: list[str]) -> list[str]:
    """List lines that use a word pointing at implementation."""
    return [
        f"{rel}:{number}  {line.strip()}"
        for number, line in enumerate(lines, 1)
        if IMPLEMENTATION.search(line)
    ]


def without_failure_scenario(rel: str, lines: list[str]) -> list[str]:
    """List requirements none of whose scenarios mention an error, refusal or failure."""
    blocks: list[tuple[int, list[str]]] = []
    for number, line in enumerate(lines, 1):
        if REQUIREMENT.match(line):
            blocks.append((number, []))
        elif blocks and (SCENARIO.match(line) or line.startswith(("- ", "  "))):
            blocks[-1][1].append(line)
    return [
        f"{rel}:{number}  {lines[number - 1].strip()}"
        for number, body in blocks
        if not any(FAILURE.search(text) for text in body)
    ]


def size_line(rel: str, lines: list[str]) -> str:
    """Summarize one spec's size."""
    reqs = sum(1 for line in lines if REQUIREMENT.match(line))
    scens = sum(1 for line in lines if SCENARIO.match(line))
    return f"{rel}  lines={len(lines)} requirements={reqs} scenarios={scens}"


def terminology(texts: list[str]) -> list[str]:
    """Count the competing terms; say so when more than one is in use."""
    joined = "\n".join(texts).lower()
    counts = {term: joined.count(term) for term in TERMS}
    if sum(1 for count in counts.values() if count) < 2:
        return []
    summary = ", ".join(f"{term}: {count}" for term, count in counts.items())
    return [f"mixed terms ({summary})"]


def archive_names(root: Path) -> list[str]:
    """List archived change names, sorted by name."""
    archive = root / "openspec" / "changes" / "archive"
    return sorted(p.name for p in archive.iterdir() if p.is_dir()) if archive.is_dir() else []


def archives_since_review(root: Path) -> str:
    """Say how many archived changes are not listed in the marker file.

    The marker lists every archive that existed at the last full review. Archive
    names carry only a date, so changes archived on one day have no usable order;
    a set difference needs none.
    """
    names = archive_names(root)
    marker = root / MARKER
    if not marker.is_file():
        return f"never reviewed ({len(names)} archives)"
    reviewed = set(marker.read_text(encoding="utf-8").split())
    return f"{len([name for name in names if name not in reviewed])} archives since the last review"


def report(root: Path, change: str | None) -> list[str]:
    """Build the whole report as lines of text."""
    sections: dict[str, list[str]] = {
        "negative-only-outcome": [],
        "implementation-term": [],
        "no-failure-scenario": [],
        "terminology": [],
        "sizes": [],
    }
    texts = []
    for path in spec_files(root, change):
        rel = path.relative_to(root).as_posix()
        lines = path.read_text(encoding="utf-8").splitlines()
        texts.append("\n".join(lines))
        sections["negative-only-outcome"] += negative_only(rel, lines)
        sections["implementation-term"] += implementation_terms(rel, lines)
        sections["no-failure-scenario"] += without_failure_scenario(rel, lines)
        sections["sizes"].append(size_line(rel, lines))
    sections["terminology"] = terminology(texts)
    sections["archives-since-last-review"] = [archives_since_review(root)]
    out: list[str] = []
    for heading, found in sections.items():
        out += [f"## {heading}", *(found or ["none"]), ""]
    return out


def mark(root: Path) -> int:
    """Write every archived change name to the marker file, one per line."""
    names = archive_names(root)
    if not names:
        print("no archived change to mark", file=sys.stderr)
        return 1
    (root / MARKER).write_text("\n".join(names) + "\n", encoding="utf-8")
    print(f"marked {len(names)} archives as reviewed")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Print the report, or record the review marker with ``--mark``."""
    parser = argparse.ArgumentParser(description="List candidates for the spec reviewer.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--change", help="look only at this change's delta specs")
    parser.add_argument("--mark", action="store_true", help="record all archives as reviewed")
    args = parser.parse_args(argv)
    if args.mark:
        return mark(args.root)
    print("\n".join(report(args.root, args.change)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
