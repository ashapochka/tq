"""The files of the repository, as git sees them."""

import subprocess

from support.team_files import ROOT


def tracked_files() -> list[str]:
    """Every file git tracks or would track (untracked and not ignored), from the repo root."""
    done = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.splitlines()
