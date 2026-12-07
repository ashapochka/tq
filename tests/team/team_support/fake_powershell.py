"""A fake ``powershell.exe`` that records what it is given, so no test shows a real toast.

This machine's ``PATH`` holds the real ``powershell.exe``: every test that can start it
gives the code a folder holding only this fake (or nothing, for "not found").
"""

import base64
import json
import stat
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

_SCRIPT = """#!{python}
import base64, json, sys

raw = sys.stdin.read()
xml = base64.b64decode(raw).decode("utf-8")
with open({log!r}, "a", encoding="utf-8") as log:
    log.write(json.dumps({{"args": sys.argv[1:], "stdin": raw, "xml": xml}}) + "\\n")
sys.exit({status})
"""


def install_fake_powershell(folder: Path, log: Path, exit_status: int = 0) -> Path:
    """Write an executable ``powershell.exe`` into ``folder`` and return its path.

    It appends one JSON line (arguments, raw standard input, decoded XML) to ``log`` per
    call and exits with ``exit_status``.
    """
    folder.mkdir(parents=True, exist_ok=True)
    program = folder / "powershell.exe"
    program.write_text(
        _SCRIPT.format(python=sys.executable, log=str(log), status=exit_status),
        encoding="utf-8",
    )
    program.chmod(program.stat().st_mode | stat.S_IXUSR)
    return program


def recorded_calls(log: Path) -> list[dict[str, Any]]:
    """Read back each call: its ``args``, raw ``stdin`` and decoded ``xml``."""
    if not log.exists():
        return []
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]


def notification_of(xml: str) -> tuple[str, list[str]]:
    """Return the title and the text lines of one recorded toast XML."""
    texts = [element.text or "" for element in ET.fromstring(xml).iter("text")]
    return texts[0], texts[1].split("\n")


def shown_notifications(log: Path) -> list[tuple[str, list[str]]]:
    """Read back each notification shown: its title and its text lines."""
    return [notification_of(call["xml"]) for call in recorded_calls(log)]


def decoded_payload(stdin: str) -> str:
    """Decode a recorded standard input from base64 to its XML text."""
    return base64.b64decode(stdin).decode("utf-8")
