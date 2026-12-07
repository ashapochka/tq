"""Read the key tags of the repository map, ``STRUCTURE.md`` (ADR-37).

An entry line is ``- `PATH` (key: NAME): text``, or ``(keys: NAME, NAME)`` for several
keys; a sub-entry is indented by two spaces. A line with a key tag that does not parse
raises ``ValueError``.
"""

import re
from pathlib import Path

MAP_PATH = Path("STRUCTURE.md")

_ENTRY = re.compile(r"^(?:  )?- `([^`]+)`(?: \(keys?: ([^,():]+(?:, [^,():]+)*)\))?(?::|$)")
_TAG_START = re.compile(r"\(keys?[: ]")


def repository_root(start: Path) -> Path:
    """The nearest folder, ``start`` first and then each one above it, that holds the map.

    Raises:
        ValueError: no such folder.
    """
    for folder in (start, *start.parents):
        if (folder / MAP_PATH).is_file():
            return folder
    raise ValueError(f"no {MAP_PATH} in {start} or any folder above it")


def map_keys(text: str) -> dict[str, tuple[str, ...]]:
    """Each key of the map with its paths, in map order."""
    keys: dict[str, tuple[str, ...]] = {}
    for number, line in enumerate(text.splitlines(), start=1):
        entry = _ENTRY.match(line)
        if entry is None:
            if _TAG_START.search(line):
                raise ValueError(f"line {number}: a key tag that does not parse: {line}")
            continue
        path, names = entry.groups()
        for name in names.split(", ") if names else ():
            keys[name] = (*keys.get(name, ()), path)
    return keys


def key_table(text: str) -> dict[str, str]:
    """The ``## Keys`` table of the map: each key with its count cell (``one`` or ``many``)."""
    table: dict[str, str] = {}
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Keys"
        elif inside and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] != "Key" and not set(cells[0]) <= set("-: "):
                table[cells[0]] = cells[1]
    return table


def read_keys(path: Path = MAP_PATH) -> dict[str, tuple[str, ...]]:
    """The keys of the map file with their paths; ``ValueError`` with the reason when the
    file cannot be read or a tag does not parse."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ValueError(f"cannot read {path}: {error.strerror}") from error
    try:
        return map_keys(text)
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error


def watched_paths(path: Path = MAP_PATH) -> tuple[str, ...]:
    """The map's paths under the key "watched at G2"; ``ValueError`` with the reason when the
    file cannot be read, a tag does not parse, or no path has the key."""
    watched = read_keys(path).get("watched at G2", ())
    if not watched:
        raise ValueError(f'{path} lists no path under the key "watched at G2"')
    return watched
