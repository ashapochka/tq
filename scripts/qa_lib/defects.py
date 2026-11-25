"""The defect log, ``qa/DEFECTS.md``: parsing it and the archive gate."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

HEADING = re.compile(r"^### (D-\d{2,}) (.+)$")
FIELD = re.compile(r"^- ([a-z-]+): ?(.*)$")


@dataclass
class Defect:
    """One logged defect: its ID, title and ``- key: value`` fields."""

    id: str
    title: str
    fields: dict[str, str] = field(default_factory=dict)

    @property
    def severity(self) -> str:
        """``crash``, ``wrong`` or ``rough`` (empty if missing)."""
        return self.fields.get("severity", "")

    @property
    def status(self) -> str:
        """``open``, ``fixed``, ``verified`` or ``wontfix`` (empty if missing)."""
        return self.fields.get("status", "")

    @property
    def scenario(self) -> str:
        """The ID of the scenario that reproduces it."""
        return self.fields.get("scenario", "")


def parse_defects(text: str) -> list[Defect]:
    """Read the defects from the log text."""
    defects: list[Defect] = []
    for line in text.splitlines():
        heading = HEADING.match(line)
        if heading:
            defects.append(Defect(heading.group(1), heading.group(2)))
        elif defects and (item := FIELD.match(line)):
            defects[-1].fields[item.group(1)] = item.group(2).strip()
    return defects


def blocking(defects: list[Defect]) -> list[Defect]:
    """Open crash defects that are not deferred to a backlog item (a missing severity counts)."""
    return [
        d
        for d in defects
        if d.status == "open" and d.severity in ("crash", "") and "deferred" not in d.fields
    ]
