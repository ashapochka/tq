"""What the content blocks of one run show: the files it wrote, its handback and last text.

``transcripts.read_run`` feeds it every content block of a run's responses.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

WRITE_TOOLS = ("Write", "Edit", "NotebookEdit")


@dataclass
class Found:
    """What the content blocks of one run show: written files, and the last handback and text."""

    repo: Path
    files: set[str]
    handback: str | None = None
    text: str = ""

    @property
    def report(self) -> str:
        """The last handback message, else the last text, else an empty string."""
        return self.text if self.handback is None else self.handback

    def add(self, block: dict[str, Any]) -> None:
        """Take one content block; raise ValueError, KeyError or TypeError if malformed."""
        if block.get("type") == "text":
            self.text = str(block["text"])
        elif block.get("type") == "tool_use" and block.get("name") == "SubagentHandback":
            self.handback = str(block["input"]["message"])
        elif block.get("type") == "tool_use" and block.get("name") in WRITE_TOOLS:
            file_path = block["input"]["file_path"]
            if not isinstance(file_path, str):
                raise TypeError(file_path)
            written = Path(os.path.normpath(file_path))  # resolves "..", so it cannot climb out
            if written.is_relative_to(self.repo):
                self.files.add(str(written.relative_to(self.repo)))
