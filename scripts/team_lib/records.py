"""Where the team's records are, and how the notebooks read the CSV ones.

The records live in ``docs/team``; the variable ``TEAM_RECORDS`` points elsewhere
(the notebook test reads a small snapshot that way).
"""

import csv
import os
from collections.abc import Mapping
from pathlib import Path

from .csvfile import Row, read_rows

RECORDS_VARIABLE = "TEAM_RECORDS"


def records_dir(environ: Mapping[str, str], default: Path) -> Path:
    """Return the folder the variable names, or ``default`` when it is unset or empty.

    Raises:
        ValueError: the variable is set to a relative path.
    """
    value = environ.get(RECORDS_VARIABLE, "")
    if not value:
        return default
    folder = Path(value)
    if not folder.is_absolute():
        raise ValueError(f"{RECORDS_VARIABLE} must be an absolute path, not '{value}'")
    return folder


def default_records() -> Path:
    """Return ``docs/team`` of the repository this module lives in."""
    return Path(__file__).resolve().parents[2] / "docs" / "team"


def path(name: str) -> Path:
    """Return the path of the record ``name`` in the records folder."""
    return records_dir(os.environ, default_records()) / name


def load(name: str) -> list[Row]:
    """Read the CSV record ``name`` with the header its first line gives.

    Raises:
        FileNotFoundError: the record is missing (a chart must not draw empty by silence).
        OSError: the file cannot be read.
        ValueError: the file is not readable CSV; the message names it.
    """
    file = path(name)
    with file.open(encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle), [])
    return read_rows(file, header)
