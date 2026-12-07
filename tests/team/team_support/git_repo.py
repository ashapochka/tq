"""One hermetic way for a test to run a writing git command in a throwaway repository.

The developer's own git configuration (signing, hooks, a default branch, an identity) must
not change what a test does, so the command runs without any inherited ``GIT_*`` variable
(configuration given in the environment, ``GIT_DIR``, ``GIT_INDEX_FILE``), with the
repository folder as ``HOME`` and ``XDG_CONFIG_HOME``, no system or global configuration
and a fixed author and committer. The rest of the environment (such as ``PATH``) is kept.
"""

import os
import subprocess
from pathlib import Path

IDENTITY = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}


def git(repo: Path, *args: str) -> str:
    """Run ``git -C repo args`` cut off from the developer's configuration.

    Args:
        repo: The repository folder (it must exist).
        *args: The git arguments, the subcommand first.

    Returns:
        The standard output of the command. A failing command raises.
    """
    # The repository folder is the home: it exists for ``git init`` too, and git writes
    # nothing to HOME, so no file lands outside the test's own folder.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env |= {
        "HOME": str(repo),
        "XDG_CONFIG_HOME": str(repo),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        **IDENTITY,
    }
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return result.stdout
