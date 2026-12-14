"""Scan the files a commit could carry, or the whole git history, for secrets (ADR-46, D3).

The scan runs the gitleaks binary bundled in the ``nogoo9-gitleaks`` wheel, never the wheel's
console script (which can download a binary). Before every run it checks the binary's sha256
against the pinned official release. Results go to standard output, one line per leak
(``path:line: rule``, never the secret), then a summary line; errors go to standard error.

Usage: ``uv run python scripts/secret_scan.py [--history] [--root PATH]``. Without options it
scans the tracked and untracked, not ignored, files of the git top level of the current
folder. With ``--history`` it scans every commit of every ref. A false positive is marked
inline with ``gitleaks:allow`` and a reason on the same line.

Exit 0 when there are no leaks, 1 when there are leaks, 2 when the scan could not run
(gitleaks missing, not the pinned release, or failed) or on a usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from secret_scan_files import (
    IGNORE_COPY,
    IGNORE_FILE,
    TIMEOUT,
    ScanError,
    clone_mirror,
    copy_tree,
    git_output,
)

GITLEAKS_VERSION = "8.30.1"
GITLEAKS_SHA256 = "88f91962aa2f93ac6ab281d553b9e125f5197bbbce38f9f2437f7299c32e5509"
COMMIT_CHARS = 7
# gitleaks' default rules plus Google's documented public prefixes (ADR-47)
GITLEAKS_CONFIG = r"""[extend]
useDefault = true

[[rules]]
id = "google-oauth-client-secret"
description = "Google OAuth client secret"
regex = '''GOCSPX-[A-Za-z0-9_-]{20,}'''

[[rules]]
id = "google-refresh-token"
description = "Google OAuth refresh token"
regex = '''\b1//[A-Za-z0-9_-]{40,}'''
"""


@dataclass(frozen=True)
class Leak:
    """One finding: where it is and which rule matched; the secret itself is never kept."""

    path: str
    line: int
    rule: str
    commit: str = ""


@dataclass(frozen=True)
class ScanResult:
    """The leaks of one scan and how many files (or commits) it covered."""

    leaks: list[Leak]
    scanned: int


def find_binary() -> Path | None:
    """Return the wheel's bundled gitleaks, found without importing the package."""
    spec = importlib.util.find_spec("nogoo9_gitleaks")
    folders = (spec.submodule_search_locations if spec else None) or []
    candidates = [Path(folder) / "bin" / "gitleaks" for folder in folders]
    return next((path for path in candidates if path.is_file()), None)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def binary_matches(path: Path, sha256: str = GITLEAKS_SHA256) -> bool:
    return sha256_of(path) == sha256


def original_path(path: str, prefix: str) -> str:
    """Name the repository file again: in tree mode the copy of .gitleaksignore has another name."""
    return IGNORE_FILE if prefix and path == IGNORE_COPY else path


def read_report(report: Path, status: int, prefix: str) -> list[Leak]:
    """Read gitleaks' JSON report; a missing or unreadable one means the run failed."""
    try:
        items = json.loads(report.read_text(encoding="utf-8"))
        return [
            Leak(
                original_path(str(item["File"]).removeprefix(prefix), prefix),
                int(item["StartLine"]),
                str(item["RuleID"]),
                str(item.get("Commit", "")),
            )
            for item in items
        ]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ScanError(f"gitleaks failed with exit status {status}") from error


def run_gitleaks(command: list[str], folder: Path, prefix: str) -> list[Leak]:
    """Run gitleaks in ``folder`` with its own config, ignore folder and no GITLEAKS_* variable.

    Exit 0 is clean; anything else must come with leaks in the report.
    """
    report_path, config = folder / "report.json", folder / "gitleaks.toml"
    config.write_text(GITLEAKS_CONFIG, encoding="utf-8")
    command = [*command, "--config", str(config), "--gitleaks-ignore-path", str(folder)]
    command = [*command, "--report-format", "json", "--report-path", str(report_path)]
    env = {k: v for k, v in os.environ.items() if not k.startswith("GITLEAKS_")}
    status = subprocess.run(
        command, capture_output=True, check=False, timeout=TIMEOUT, cwd=folder, env=env
    )
    if status.returncode == 0:
        return []
    leaks = read_report(report_path, status.returncode, prefix)
    if not leaks:
        raise ScanError(f"gitleaks failed with exit status {status.returncode}")
    return leaks


def scan_tree(root: Path, binary: Path) -> ScanResult:
    """Scan a copy of the candidate files (``gitleaks dir`` does not follow .gitignore)."""
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder) / "tree"
        copied = copy_tree(root, tree)
        command = [str(binary), "dir", "--no-banner", "--redact", "--exit-code", "1", str(tree)]
        return ScanResult(run_gitleaks(command, Path(folder), f"{tree}/"), copied)


def scan_history(root: Path, binary: Path) -> ScanResult:
    """Scan every commit of every ref."""
    with tempfile.TemporaryDirectory() as folder:
        mirror = Path(folder) / "mirror"
        commits = clone_mirror(root, mirror)
        command = [str(binary), "git", "--no-banner", "--redact", "--log-opts=--all"]
        command.append(str(mirror))
        return ScanResult(run_gitleaks(command, Path(folder), ""), commits)


def leak_line(leak: Leak) -> str:
    place = f"{leak.path}:{leak.line}: {leak.rule}"
    return f"{leak.commit[:COMMIT_CHARS]} {place}" if leak.commit else place


def report(result: ScanResult, unit: str) -> int:
    """Print the leaks and the summary line; return the exit status."""
    for leak in result.leaks:
        print(leak_line(leak))
    count = len(result.leaks)
    if count == 0:
        print(f"secret scan: no leaks in {result.scanned} {unit}")
    else:
        print(f"secret scan: {count} leak{'s' if count > 1 else ''} found")
    return 1 if count else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan for secrets with the pinned gitleaks.")
    parser.add_argument("--history", action="store_true", help="scan every commit of every ref")
    parser.add_argument("--root", type=Path, help="the repository (default: git top level)")
    args = parser.parse_args(argv)
    binary = find_binary()
    if binary is None:
        print("secret scan: gitleaks is not installed; run uv sync", file=sys.stderr)
        return 2
    try:
        if not binary_matches(binary):
            message = f"the gitleaks binary is not the pinned release (sha256 {sha256_of(binary)})"
            print(f"secret scan: {message}", file=sys.stderr)
            return 2
        root = args.root or Path(git_output(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        if args.history:
            return report(scan_history(root, binary), "commits")
        return report(scan_tree(root, binary), "files")
    except (ScanError, subprocess.SubprocessError, OSError) as error:
        print(f"secret scan: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
