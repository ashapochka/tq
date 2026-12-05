"""Decision-record helpers: read one ADR file and list the mentions of missing decisions.

Two test files use them: ``tests/records/unit/test_arch_docs.py`` runs them on samples, and
``tests/shared/unit/test_arch_docs_shared.py`` runs them on the real repository.
Nothing here reads a project file until a test calls a function.
"""

import re
from dataclasses import dataclass, field

HEADING = re.compile(r"^# ADR-(?P<num>\d{2}) (?P<title>.+)$")
FIELD = re.compile(r"^- (?P<key>[a-z-]+): ?(?P<value>.*)$")
SECTION = re.compile(r"^## (?P<name>.+)$")
REFERENCE = re.compile(r"\bADR-(\d{2})\b")


@dataclass
class Adr:
    """One decision record: its file name, number, title, fields and sections."""

    file: str
    num: str = ""
    title: str = ""
    fields: dict[str, str] = field(default_factory=dict)
    sections: dict[str, str] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)


def parse_adr(file: str, text: str) -> Adr:
    """Read one ADR file into its heading, fields and sections.

    Args:
        file: The file name, used in problem messages and to check the number.
        text: The whole file text.

    Returns:
        The record, with ``problems`` listing what could not be read.
    """
    adr = Adr(file)
    lines = text.splitlines()
    match = HEADING.match(lines[0]) if lines else None
    if match is None:
        adr.problems.append(f"{file}: the first line must be '# ADR-NN Title'")
    else:
        adr.num, adr.title = match["num"], match["title"]
    current: str | None = None
    for line in lines[1:]:
        section = SECTION.match(line)
        if section:
            current = section["name"]
            adr.sections[current] = ""
        elif current is not None:
            adr.sections[current] += line + "\n"
        elif FIELD.match(line):
            found = FIELD.match(line)
            assert found is not None
            adr.fields[found["key"]] = found["value"].strip()
    return adr


def check_references(files: dict[str, str], known: set[str]) -> list[str]:
    """List ``ADR-nn`` mentions that name no existing decision."""
    return [
        f"{name}:{number}: ADR-{num} does not exist"
        for name, text in files.items()
        for number, line in enumerate(text.splitlines(), 1)
        for num in REFERENCE.findall(line)
        if num not in known
    ]
