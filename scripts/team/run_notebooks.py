"""Run the team's notebooks and write them back with their outputs, cleaned.

Usage: ``uv run python scripts/team/run_notebooks.py [--records DIR] [--out DIR] [NAME ...]``

Each notebook of the notebooks folder (map: notebooks), or the NAMEs given, runs in its own
Python kernel, with the records folder given with ``--records`` in the kernel's
``TEAM_RECORDS``; without it the variable is left out and the notebook finds the run records
folder and the carried records folder: the map's ``run records`` and ``team folder`` keys
name them (read by ``team_lib/records.py``). A notebook with a failing cell, or a cell that
wrote to standard error, is reported and not written. The others are written to ``--out``
(default: in place) in a fixed layout, so a second run on unchanged records writes the
same bytes. ``problems`` checks a committed notebook.

Exit status: 0 every notebook ran; 1 some notebook failed; 2 a usage error, an unknown
notebook name or a missing records or output folder (nothing ran).
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import nbformat
from jupyter_client.kernelspec import NoSuchKernel
from nbclient import NotebookClient
from nbclient.exceptions import CellTimeoutError, DeadKernelError

from team_lib import records as team_records
from team_lib.notebook_rules import clean, problems

RECORDS_VARIABLE = "TEAM_RECORDS"
CELL_TIMEOUT_SECONDS = 120
# How long to wait for a new kernel to answer; nbclient's 60 s default ran out under the
# gate's parallel load (B-137).
STARTUP_TIMEOUT_SECONDS = 300
FONT_CACHE_LINE = "Matplotlib is building the font cache"
__all__ = ["clean", "main", "problems"]  # clean and problems live in team_lib.notebook_rules


def _text(output: dict[str, Any]) -> str:
    text = output["text"]
    return text if isinstance(text, str) else "".join(text)


def _drop_font_cache(notebook: Any) -> None:
    """Remove the font-cache lines a cold matplotlib writes to standard error (ADR-33).

    An output left empty is dropped; one with other lines keeps them, so they are reported.
    """
    for cell in (c for c in notebook.cells if c.cell_type == "code"):
        kept = []
        for output in cell.outputs:
            if output.output_type == "stream" and output.name == "stderr":
                lines = _text(output).splitlines(keepends=True)
                output.text = "".join(
                    line for line in lines if not line.startswith(FONT_CACHE_LINE)
                )
                if not output.text:
                    continue
            kept.append(output)
        cell.outputs = kept


def _failure(notebook: Any) -> str | None:
    """The first failed cell or stderr output of an executed notebook, in words."""
    for number, cell in enumerate(notebook.cells, start=1):
        for output in cell.get("outputs", []):
            if output.output_type == "error":
                return f"cell {number} failed: {output.ename}: {output.evalue}"
            if output.output_type == "stream" and output.name == "stderr":
                return f"cell {number} wrote to stderr: {_text(output).splitlines()[0]}"
    return None


def _kernel_environment(records: Path | None) -> dict[str, str]:
    """Our environment, with ``TEAM_RECORDS`` set to ``records``, or left out when None."""
    environment = {k: v for k, v in os.environ.items() if k != RECORDS_VARIABLE}
    if records is not None:
        environment[RECORDS_VARIABLE] = str(records)
    return environment


def _execute(path: Path, records: Path | None, timeout: int) -> tuple[Any, str | None]:
    """Run one notebook in a new kernel; return it with the failure found, if any."""
    notebook = nbformat.reads(path.read_text(encoding="utf-8"), as_version=4)
    current = [-1]  # the index of the cell that started last; -1 before any started

    def note_cell(cell: Any, cell_index: int) -> None:
        current[0] = cell_index

    client = NotebookClient(
        notebook,
        timeout=timeout,
        startup_timeout=STARTUP_TIMEOUT_SECONDS,
        kernel_name="python3",
        allow_errors=True,
        resources={"metadata": {"path": str(path.parent)}},
        on_cell_start=note_cell,
    )
    try:
        client.execute(env=_kernel_environment(records))
    except CellTimeoutError:
        return notebook, f"cell {current[0] + 1} timed out after {timeout} s"
    except DeadKernelError:
        return notebook, f"the kernel died in cell {current[0] + 1}"
    except NoSuchKernel as error:
        return notebook, f"cannot start the kernel: {error}"
    except RuntimeError as error:
        if current[0] < 0:
            return notebook, f"cannot start the kernel: {error}"
        return notebook, f"cell {current[0] + 1} failed: RuntimeError: {error}"
    _drop_font_cache(notebook)
    return notebook, _failure(notebook)


def _write(notebook: Any, target: Path) -> None:
    text = json.dumps(clean(notebook), indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    target.write_text(text, encoding="utf-8")


def _run_one(path: Path, records: Path | None, out: Path, timeout: int) -> bool:
    """Run and write one notebook; print its line. Return True when it passed."""
    started = time.monotonic()
    notebook, failure = _execute(path, records, timeout)
    if failure:
        print(f"{path.stem}: {failure}")
        return False
    _write(notebook, out / path.name)
    print(f"ran {path.stem} in {time.monotonic() - started:.1f} s")
    return True


def _defaults(parser: argparse.ArgumentParser) -> tuple[Path, str]:
    """Return the default notebooks folder and the help's words on the two default records
    folders; a missing or broken map is a usage error."""
    try:
        run_home = team_records.map_path(team_records.RUN_RECORDS_KEY)
        carried_home = team_records.map_path(team_records.CARRIED_RECORDS_KEY)
        notebooks = team_records.repository() / team_records.map_path("notebooks")
    except ValueError as error:
        parser.error(str(error))
    return notebooks, f"(default: {run_home} and {carried_home})"


def main(argv: list[str] | None = None) -> int:
    """Run the notebooks and report each; see the module's docstring for the exit status."""
    parser = argparse.ArgumentParser(description="Run the team's notebooks.")
    parser.add_argument("names", nargs="*", metavar="NAME", help="notebooks (default: all)")
    parser.add_argument("--out", type=Path, help="write the notebooks here (default: in place)")
    records_option = parser.add_argument("--records", type=Path, default=None, metavar="DIR")
    notebooks, homes = _defaults(parser)  # after the options, so a usage error names them
    records_option.help = f"one folder holding every record, such as a test snapshot {homes}"
    parser.add_argument("--notebooks", type=Path, default=notebooks, help=argparse.SUPPRESS)
    parser.add_argument("--timeout", type=int, default=CELL_TIMEOUT_SECONDS, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    folder: Path = args.notebooks
    names = [name.removesuffix(".ipynb") for name in args.names]
    for name in names:
        if not (folder / f"{name}.ipynb").is_file():
            print(f"no notebook named '{name}' in {folder}")
            return 2
    paths = [folder / f"{name}.ipynb" for name in names] or sorted(folder.glob("*.ipynb"))
    records: Path | None = None
    if args.records is not None:
        records = args.records.absolute()
        if not records.is_dir():
            print(f"no records folder {records}")
            return 2
    out: Path = args.out or folder
    if not out.is_dir():
        print(f"no output folder {out}")
        return 2
    failed = 0
    for path in paths:
        if not _run_one(path, records, out, args.timeout):
            failed += 1
    print(f"notebooks run: {len(paths)}, failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
