"""Read the findings counts of the ``## Reviews`` table of a change's acceptance report.

The ``findings-kept`` KPI of ``role_kpis.py`` is computed from these counts; how it is
measured is in ``docs/team/kpis.md``.
"""

import re
from pathlib import Path

from .estimates import Estimate

REVIEWS_HEADING = "## Reviews"
CHECKER = re.compile(r"^[a-z][a-z0-9-]*")
LEADING_NUMBER = re.compile(r"\d+")


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _count(cell: str) -> int:
    """The leading number of a cell (``2 (1 minor)`` counts 2); a dash or any text counts none."""
    found = LEADING_NUMBER.match(cell)
    return int(found.group()) if found else 0


def _checked(header: list[str]) -> list[str]:
    """Return the header cells of the table; raise ValueError if a counted column is missing."""
    for column in ("Findings", "Dismissed"):
        if column not in header:
            raise ValueError(f"the Reviews table has no '{column}' column")
    return header


def _row(header: list[str], cells: list[str]) -> tuple[str, int, int]:
    """Return (checker, findings, dismissed) of one row; raise ValueError if it is short."""
    if len(cells) < len(header):
        raise ValueError("a Reviews row has fewer cells than its header")
    found = CHECKER.match(cells[0])
    return (
        found.group() if found else "",
        _count(cells[header.index("Findings")]),
        _count(cells[header.index("Dismissed")]),
    )


def findings_counts(acceptance_text: str) -> list[tuple[str, int, int]]:
    """Return (checker, findings, dismissed) for each row of the ``## Reviews`` table.

    The checker is the role name that leads the Agent cell. A text without that section, or
    a section without a table, gives an empty list.

    Raises:
        ValueError: the table has no Findings or Dismissed column, or a row has fewer cells
            than the header (the message does not name the file; ``read_reviews`` adds it).
    """
    counts: list[tuple[str, int, int]] = []
    in_section = False
    header: list[str] | None = None
    for line in acceptance_text.splitlines():
        if line.startswith("#"):
            in_section = line.strip() == REVIEWS_HEADING
            header = None
            continue
        if not (in_section and line.startswith("|")):
            continue
        if line.startswith("|--"):
            continue
        cells = _cells(line)
        if header is None:
            header = _checked(cells)
        else:
            counts.append(_row(header, cells))
    return counts


def read_reviews(archive: Path, changes: list[Estimate]) -> dict[str, list[tuple[str, int, int]]]:
    """Return the counts of each change that has an ``acceptance.md`` in its archive folder.

    The folder of a change is ``<archived date>-<change>``.
    """
    files = {c.change: archive / f"{c.archived}-{c.change}" / "acceptance.md" for c in changes}
    reviews: dict[str, list[tuple[str, int, int]]] = {}
    for change, file in files.items():
        if not file.is_file():
            continue
        try:
            reviews[change] = findings_counts(file.read_text(encoding="utf-8"))
        except ValueError as error:
            raise ValueError(f"{file}: {error}") from None
    return reviews
