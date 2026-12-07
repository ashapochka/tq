"""Copy the team core into another project (ADR-41).

Usage: ``uv run python scripts/team/copy_core.py [--force] TARGET``

The source is the repository this file lives in. With ``--force`` the paths that already
exist in TARGET are replaced and listed.

Exit status: 0 done; 2 a refusal (one line on standard error, nothing written) or an
argument error. Status 1 is not used.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

from team_lib import core_copy, repo_map

NEXT_LINE = "next: follow the team-adoption skill (.claude/skills/team-adoption/SKILL.md)"


def main(argv: list[str] | None = None) -> int:
    """Run the command; return the exit status."""
    parser = argparse.ArgumentParser(prog="copy_core.py", description="Copy the team core.")
    parser.add_argument("--force", action="store_true", help="replace the paths that exist")
    parser.add_argument("target", metavar="TARGET", type=Path, help="an existing project folder")
    args = parser.parse_args(argv)
    try:
        source = repo_map.repository_root(Path(__file__).resolve().parent)
        result = core_copy.copy_core(source, args.target, args.force, date.today())
    except (core_copy.CopyRefused, ValueError) as error:
        print(f"copy_core: {error}", file=sys.stderr)
        return 2
    for line in result.warnings:
        print(line, file=sys.stderr)
    for rel in result.replaced:
        print(f"replaced {rel}")
    print(
        f"copied {result.copied} core files, wrote {result.written} other files into {args.target}"
    )
    print(NEXT_LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
