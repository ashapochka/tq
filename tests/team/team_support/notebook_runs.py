"""Helpers for the runner's tests: run fixture notebooks through ``main`` and read the result."""

import contextlib
import io
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import run_notebooks

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "notebooks"


@dataclass
class Run:
    """What a call of ``main`` returned and printed, and where it wrote."""

    code: int
    text: str
    out: Path


def run_main(argv: list[str]) -> tuple[int, str]:
    """Call ``main`` and return its exit code and what it printed on stdout.

    The runner writes nothing to its own stderr; anything there comes from a library or
    the kernel and stays in pytest's capture.
    """
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = run_notebooks.main(argv)
    return code, out.getvalue()


def run_fixtures(out: Path, records: Path, names: list[str], *options: str) -> Run:
    """Run the named fixture notebooks into ``out`` with ``records`` as the records folder."""
    out.mkdir(parents=True, exist_ok=True)
    argv = ["--notebooks", str(FIXTURES), "--records", str(records), "--out", str(out)]
    code, text = run_main([*argv, *options, *names])
    return Run(code, text, out)


def run_in_new_folder(base: Path, names: list[str], *options: str) -> Run:
    """Run fixture notebooks with a fresh records folder and output folder under ``base``."""
    records = base / "records"
    records.mkdir(exist_ok=True)
    return run_fixtures(base / "out", records, names, *options)


def load(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return result


def markdown_outputs(notebook: dict[str, Any]) -> list[str]:
    """The text/markdown result of each cell output of a notebook."""
    return [
        "".join(output["data"]["text/markdown"])
        for cell in notebook.get("cells", [])
        for output in cell.get("outputs", [])
        if "text/markdown" in output.get("data", {})
    ]


def stdout_text(notebook: dict[str, Any]) -> str:
    """All stdout stream text of a notebook's cells."""
    return "".join(
        "".join(output["text"])
        for cell in notebook["cells"]
        for output in cell.get("outputs", [])
        if output.get("output_type") == "stream" and output.get("name") == "stdout"
    )
