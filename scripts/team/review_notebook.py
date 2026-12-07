"""Turn a Jupyter notebook into the plain text a reviewer reads (used by the review diff).

Each cell becomes a header line and its source; each output becomes one summary line, so
images and other bulky output never reach a diff.
"""

import json
from typing import Any


def joined(value: object) -> str:
    """Return a notebook text field (a string or a list of strings) as one string."""
    return "".join(value) if isinstance(value, list) else str(value)


def output_lines(output: dict[str, Any]) -> list[str]:
    """Summarize one cell output: one line per image; otherwise one line.

    Without an image, the line names the text/plain data if there is any, else the first
    mime type; an output with no data gets just its type.
    """
    kind = output.get("output_type")
    if kind == "stream":
        return [
            f"[output] stream {output.get('name')} ({len(joined(output.get('text', '')))} chars)"
        ]
    if kind == "error":
        return [f"[output] error {output.get('ename')}"]
    data = output.get("data", {})
    images = [
        f"[output] {kind} {mime} omitted ({len(joined(data[mime]))} bytes)"
        for mime in data
        if mime.startswith("image/")
    ]
    if images:
        return images
    if not data:
        return [f"[output] {kind}"]
    mime = "text/plain" if "text/plain" in data else next(iter(data))
    return [f"[output] {kind} {mime} ({len(joined(data[mime]))} chars)"]


def strip_notebook(text: str) -> str:
    """Return a notebook as plain text: each cell's source and a line per output.

    Metadata, execution counts and the content of outputs are dropped. Text that is not
    a JSON notebook is returned unchanged.
    """
    lines: list[str] = []
    try:
        for number, cell in enumerate(json.loads(text)["cells"], start=1):
            lines.append(f"=== cell {number} {cell.get('cell_type')} ===")
            lines.extend(joined(cell.get("source", "")).splitlines())
            for output in cell.get("outputs", []):
                lines.extend(output_lines(output))
    except (ValueError, KeyError, TypeError, AttributeError):
        return text
    return "".join(f"{line}\n" for line in lines)
