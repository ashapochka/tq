"""Where the team's records are, and how the notebooks read the CSV ones.

The run records (ledger, work records, time records, defects, retro log) and the carried
records and formats (estimates, KPI record, prices) each have a folder; the repository map,
``STRUCTURE.md``, names each kind's folder (ADR-37). The variable ``TEAM_RECORDS`` names
one folder for both kinds (the notebook test reads a small snapshot that way).
"""

import csv
import os
from collections.abc import Callable, Mapping
from pathlib import Path

from . import repo_map
from .csvfile import Row, read_rows

RECORDS_VARIABLE = "TEAM_RECORDS"
RUN_RECORDS_KEY = "run records"
CARRIED_RECORDS_KEY = "team folder"


def repository() -> Path:
    """Return the root of the repository this module lives in (the nearest folder with the map).

    Raises:
        ValueError: no folder above this module holds the map.
    """
    return repo_map.repository_root(Path(__file__).resolve().parent)


def map_path(key: str, map_file: Path | None = None) -> Path:
    """Return the one path the map gives under ``key``, relative to the repository root.

    Raises:
        ValueError: the map cannot be read, a tag does not parse, or ``key`` names no path
            or more than one.
    """
    path = map_file or repository() / "STRUCTURE.md"
    paths = repo_map.read_keys(path).get(key, ())
    if not paths:
        raise ValueError(f'{path}: the key "{key}" names no path')
    if len(paths) > 1:
        raise ValueError(f'{path}: the key "{key}" names {len(paths)} paths; it must name one')
    return Path(paths[0])


def records_dir(environ: Mapping[str, str], default: Callable[[], Path]) -> Path:
    """Return the folder the variable names, or what ``default`` gives when it is unset or empty.

    ``default`` is called only then, so a broken map does not matter while the variable is set.

    Raises:
        ValueError: the variable is set to a relative path, or ``default`` fails.
    """
    value = environ.get(RECORDS_VARIABLE, "")
    if not value:
        return default()
    folder = Path(value)
    if not folder.is_absolute():
        raise ValueError(f"{RECORDS_VARIABLE} must be an absolute path, not '{value}'")
    return folder


def default_records() -> Path:
    """Return the run records folder of the repository this module lives in."""
    return repository() / map_path(RUN_RECORDS_KEY)


def default_carried() -> Path:
    """Return the carried records folder of the repository this module lives in."""
    return repository() / map_path(CARRIED_RECORDS_KEY)


def path(name: str) -> Path:
    """Return the path of the run record ``name``."""
    return records_dir(os.environ, default_records) / name


def carried_path(name: str) -> Path:
    """Return the path of the carried record or format ``name``."""
    return records_dir(os.environ, default_carried) / name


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
