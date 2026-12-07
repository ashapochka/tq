"""The defect log (map: defect log): the archive gate. The grammar lives in the team core."""

from __future__ import annotations

from team_lib.defect_log import Defect, parse_defects

__all__ = ["Defect", "blocking", "parse_defects"]  # the parser is the core's, kept importable here


def blocking(defects: list[Defect]) -> list[Defect]:
    """Open crash defects that are not deferred to a backlog item (a missing severity counts)."""
    return [
        d
        for d in defects
        if d.status == "open" and d.severity in ("crash", "") and "deferred" not in d.fields
    ]
