"""The fake ``powershell.exe`` of ``@fake-powershell``."""

from __future__ import annotations

import stat
import sys
from pathlib import Path

FAKE_POWERSHELL = """\
#!{python}
import sys

sys.stdin.read()
if {fail}:
    sys.stderr.write("fake powershell failed\\n")
    sys.exit(1)
"""


def install_fake_powershell(folder: Path, mode: str) -> None:
    """Put an executable ``powershell.exe`` in ``folder``; ``mode`` is ``ok`` or ``fail``."""
    folder.mkdir()
    script = folder / "powershell.exe"
    script.write_text(FAKE_POWERSHELL.format(python=sys.executable, fail=mode == "fail"))
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
