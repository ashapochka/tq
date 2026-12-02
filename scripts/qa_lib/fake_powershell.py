"""The fake ``powershell.exe`` of ``@fake-powershell``."""

from __future__ import annotations

import stat
import sys
from pathlib import Path

TOASTS_FILE = "toasts.txt"

FAKE_POWERSHELL = """\
#!{python}
import base64
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:  # input that is not base64 XML shows no toast, and is not an error of the fake
    document = ET.fromstring(base64.b64decode(sys.stdin.read()).decode("utf-8"))
except (ValueError, ET.ParseError):
    document = ET.Element("toast")
with (Path(__file__).parent / "{record}").open("a", encoding="utf-8") as record:
    for element in document.iter("text"):
        record.write((element.text or "") + "\\n")
if {fail}:
    sys.stderr.write("fake powershell failed\\n")
    sys.exit(1)
"""


def install_fake_powershell(folder: Path, mode: str) -> None:
    """Put an executable ``powershell.exe`` in ``folder``; ``mode`` is ``ok`` or ``fail``."""
    folder.mkdir()
    script = folder / "powershell.exe"
    script.write_text(
        FAKE_POWERSHELL.format(python=sys.executable, fail=mode == "fail", record=TOASTS_FILE)
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)


def take_toasts(folder: Path) -> list[str]:
    """The toast lines the fake recorded in ``folder``, which it forgets; ``[]`` if none."""
    record = folder / TOASTS_FILE
    if not record.exists():
        return []
    lines = record.read_text(encoding="utf-8").splitlines()
    record.unlink()
    return lines
