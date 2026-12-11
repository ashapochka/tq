"""The committed notebook is clean and runs on a fixed snapshot of the team records (D6)."""

import ast
import contextlib
import io
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

import run_notebooks
from team_support.notebook_runs import markdown_outputs, one_kernel_at_a_time

REPO_ROOT = Path(__file__).resolve().parents[3]
NOTEBOOKS = REPO_ROOT / "notebooks"
NOTEBOOK = NOTEBOOKS / "team-analytics.ipynb"
SNAPSHOT = REPO_ROOT / "tests" / "team" / "fixtures" / "team-records"
CHARTS = 17


@dataclass
class Run:
    code: int
    text: str
    written: dict[str, Any]


@pytest.fixture(scope="module")
def snapshot_run(tmp_path_factory: pytest.TempPathFactory) -> Run:
    """Run the notebook once on the snapshot into a temporary folder."""
    out = tmp_path_factory.mktemp("notebooks-out")
    printed = io.StringIO()
    with (
        contextlib.redirect_stdout(printed),
        contextlib.redirect_stderr(printed),
        one_kernel_at_a_time(),
    ):
        code = run_notebooks.main(["--records", str(SNAPSHOT), "--out", str(out), "team-analytics"])
    written: dict[str, Any] = {}
    if (out / NOTEBOOK.name).exists():
        written = json.loads((out / NOTEBOOK.name).read_text(encoding="utf-8"))
    return Run(code, printed.getvalue(), written)


def stdout_lines(notebook: dict[str, Any]) -> list[str]:
    return [
        line
        for cell in notebook.get("cells", [])
        for output in cell.get("outputs", [])
        if output.get("output_type") == "stream" and output.get("name") == "stdout"
        for line in "".join(output["text"]).splitlines()
    ]


def imported_modules(source: str) -> list[str]:
    """Top-level module names a source imports; relative imports are left out."""
    names: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.extend(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.append(node.module.split(".")[0])
    return names


def outside_the_standard_library(source: str) -> list[str]:
    """Imported modules that are neither standard library nor the team_lib package itself."""
    allowed = sys.stdlib_module_names | {"team_lib"}
    return [name for name in imported_modules(source) if name not in allowed]


SAMPLE_IMPORTS = "import os\nimport numpy\nfrom . import x\nfrom pathlib import Path\n"


def test_the_helper_finds_a_module_outside_the_standard_library() -> None:
    """Failing sample for ADR-33 rule 1: the helper names the one third-party import."""
    assert outside_the_standard_library(SAMPLE_IMPORTS) == ["numpy"]


def test_team_lib_imports_only_the_standard_library() -> None:
    """ADR-33 rule 1. Passes today: boundary guard."""
    for path in sorted((REPO_ROOT / "scripts" / "team" / "team_lib").glob("*.py")):
        source = path.read_text(encoding="utf-8")
        assert outside_the_standard_library(source) == [], path.name


def test_the_helper_finds_a_matplotlib_import() -> None:
    """Failing sample for ADR-33 rule 1: both import forms name matplotlib."""
    sample = "import matplotlib.pyplot as plt\nfrom matplotlib.figure import Figure\n"
    assert imported_modules(sample) == ["matplotlib", "matplotlib"]


def test_no_script_but_team_charts_imports_matplotlib() -> None:
    """ADR-33 rule 1. Passes today: boundary guard."""
    for path in sorted((REPO_ROOT / "scripts").rglob("*.py")):
        if path.name == "team_charts.py":
            continue
        source = path.read_text(encoding="utf-8")
        assert "matplotlib" not in imported_modules(source), str(path.relative_to(REPO_ROOT))


def test_the_notebooks_folder_holds_the_analytics_notebook_and_its_readme() -> None:
    assert sorted(path.name for path in NOTEBOOKS.iterdir()) == [
        "README.md",
        "team-analytics.ipynb",
    ]


def test_the_committed_notebook_has_no_problems() -> None:
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    assert run_notebooks.problems(notebook) == []


def test_the_notebook_runs_on_the_snapshot_with_exit_zero(snapshot_run: Run) -> None:
    assert snapshot_run.code == 0, snapshot_run.text


def test_the_written_copy_holds_seventeen_charts(snapshot_run: Run) -> None:
    images = [
        output
        for cell in snapshot_run.written.get("cells", [])
        for output in cell.get("outputs", [])
        if "image/png" in output.get("data", {})
    ]
    assert len(images) == CHARTS


def test_the_committed_notebook_has_a_kpis_section_before_the_costs() -> None:
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    headings = [
        line.strip()
        for cell in notebook["cells"]
        if cell["cell_type"] == "markdown"
        for line in "".join(cell["source"]).splitlines()
        if line.startswith("## ")
    ]
    assert "## KPIs" in headings
    assert "## Costs" in headings
    assert headings.index("## KPIs") < headings.index("## Costs")


def test_the_written_copy_shows_the_kpi_table_and_the_window_runs_as_markdown(
    snapshot_run: Run,
) -> None:
    shown = markdown_outputs(snapshot_run.written)
    assert any(line.startswith("| KPI | Target |") for text in shown for line in text.splitlines())
    assert any("**Agent runs of the last " in text for text in shown)


def test_the_written_copy_prints_the_estimate_outcomes(snapshot_run: Run) -> None:
    lines = stdout_lines(snapshot_run.written)
    assert any(line.startswith("cost: ") for line in lines)
    assert any(line.startswith("minutes: ") for line in lines)
