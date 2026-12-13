"""The gitleaks pin (ADR-46): the build file and the scan script agree, and only the script runs it.

Reads ``pyproject.toml``, ``scripts/`` and ``.claude/``, so it is a shared test.
"""

import re
import tomllib

from secret_scan import GITLEAKS_VERSION
from support.team_files import ROOT


def test_the_dev_group_pins_the_wheel_of_the_scanned_release() -> None:
    # rules out: a wheel version that drifts from GITLEAKS_VERSION, or a loose specifier
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pins = [d for d in data["dependency-groups"]["dev"] if d.startswith("nogoo9-gitleaks")]
    assert len(pins) == 1
    assert re.fullmatch(rf"nogoo9-gitleaks=={re.escape(GITLEAKS_VERSION)}\.post\d+", pins[0])


def test_no_script_or_team_file_mentions_uv_run_gitleaks() -> None:
    # rules out: any script or skill running `uv run gitleaks` past the pinned-binary check.
    # The scan script is not excluded: its warning names "the wheel's own command", so a real
    # call would be caught there too.
    needle = "uv run " + "gitleaks"
    holders = []
    for folder in (ROOT / "scripts", ROOT / ".claude"):
        for path in folder.rglob("*"):
            if ".claude/worktrees/" in path.as_posix():
                continue  # a mutation run's copy of the repository, ignored by git
            if path.is_file() and needle in path.read_bytes().decode("utf-8", "replace"):
                holders.append(str(path.relative_to(ROOT)))
    assert holders == []
