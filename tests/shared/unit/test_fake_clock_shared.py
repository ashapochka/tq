"""The fitness tests of the QA fake clock (ADR-28) that run on the real repository.

They read ``src/tq`` and ``qa/areas.json`` and run a real install.
The mapping checker is in ``tests/support/qa_checks.py``.
"""

from pathlib import Path

from qa_lib.explore import explore
from qa_lib.files import install_tq
from qa_lib.selection import Areas
from support.qa_checks import unmapped_clock_readers
from support.qa_fakes import scenario

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "src" / "tq"


def test_every_module_of_tq_that_reads_the_clock_maps_to_a_slow_area() -> None:
    """Fitness test 2: the slow set is selected by every file that reads the clock."""
    areas = Areas.load(REPO / "qa" / "areas.json")
    sources = {str(p.relative_to(REPO)): p.read_text() for p in sorted(SRC.rglob("*.py"))}
    assert unmapped_clock_readers(sources, areas) == []


def test_the_installed_tq_shows_a_task_as_overdue_after_the_clock_is_advanced(
    tmp_path: Path,
) -> None:
    """Fitness test 3: the shim of a real install moves the clock ``tq`` reads."""
    tq = install_tq(REPO, tmp_path / "install")
    text = "$ tq add x --due +1m\n$ tq list\n@advance 62\n$ tq list\n"
    lines = explore(scenario(text), tq, tmp_path / "work", 60)
    first, second = [i for i, line in enumerate(lines) if line == "$ tq list"]
    assert not any("(overdue)" in line for line in lines[first:second])
    assert any("(overdue)" in line for line in lines[second:])
