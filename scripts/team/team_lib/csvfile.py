"""Read and write a CSV file with a fixed header: the part the team's records share.

Each record module (the cost ledger, the work records) keeps its own checks of
the values; this module checks the shape: the header and the field count of
every row.
"""

import csv
import os
from pathlib import Path

Row = dict[str, str]


def read_rows(path: Path, header: list[str]) -> list[Row]:
    """Read a CSV file; a missing file has no rows.

    Raises:
        OSError: the file exists but cannot be read.
        ValueError: the file is not readable CSV, its header is not ``header``, or a
            row has more or fewer fields than the header. The message names the
            file (and the line), and nothing is rewritten.
    """
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            found = reader.fieldnames
    except csv.Error as error:
        raise ValueError(f"{path}: not a readable CSV file ({error})") from None
    if found != header:
        raise ValueError(f"{path}: the header is not the expected one ({','.join(header)})")
    for number, row in enumerate(rows, start=2):
        if None in row or None in row.values():
            raise ValueError(f"{path}: line {number} does not have the {len(header)} fields")
    return rows


def write_rows(path: Path, header: list[str], rows: list[Row]) -> None:
    """Write the header and the rows, replacing the file only once it is complete."""
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)
