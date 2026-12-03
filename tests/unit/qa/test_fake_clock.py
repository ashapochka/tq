"""Tests of the QA runner's fake clock: the shim, its install, ``@advance`` and the fitness tests.

The shim (``scripts/qa_lib/clock_shim.py``) is copied into the runner's install of ``tq`` and
moves ``datetime.datetime.now`` ahead by ``QA_CLOCK_OFFSET_SECONDS`` seconds (ADR-28).
"""

import os
import re
import subprocess
import sys
from datetime import UTC, datetime, timedelta, tzinfo
from pathlib import Path

import pytest

from qa_lib.clock_shim import OFFSET_VARIABLE, apply, shifted_datetime
from qa_lib.explore import explore
from qa_lib.files import install_clock_shim, install_tq
from qa_lib.locations import SandboxError
from qa_lib.model import Scenario, ScenarioError
from qa_lib.sandbox import build_env
from qa_lib.selection import Areas, select
from support.clock_reads import clock_reads
from support.qa_fakes import fake_command, run_one, scenario

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "src" / "tq"
SHIM = REPO / "scripts" / "qa_lib" / "clock_shim.py"
PTH_LINE = "import os, qa_clock_shim; qa_clock_shim.apply(os.environ)"


class FixedClock(datetime):
    """A datetime whose ``now`` is always the same moment, so a shift can be checked exactly."""

    @classmethod
    def now(cls, tz: tzinfo | None = None) -> "FixedClock":
        return cls(2026, 1, 1, 12, 0, 0, tzinfo=tz)


# --- shifted_datetime -------------------------------------------------------------------------


def test_the_variable_the_shim_reads_is_named_in_the_design() -> None:
    assert OFFSET_VARIABLE == "QA_CLOCK_OFFSET_SECONDS"


def test_a_shifted_datetime_now_is_the_base_now_plus_the_offset() -> None:
    shifted = shifted_datetime(FixedClock, 62)
    assert shifted.now(UTC) == datetime(2026, 1, 1, 12, 1, 2, tzinfo=UTC)


def test_a_shifted_datetime_now_without_a_zone_is_shifted_too() -> None:
    shifted = shifted_datetime(FixedClock, 100)
    assert shifted.now() == datetime(2026, 1, 1, 12, 1, 40)
    assert shifted.now().tzinfo is None


def test_a_shifted_datetime_leaves_the_base_class_alone() -> None:
    shifted_datetime(FixedClock, 62)
    assert FixedClock.now(UTC) == datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)


def test_a_shifted_datetime_is_a_subclass_whose_other_methods_are_the_bases() -> None:
    shifted = shifted_datetime(FixedClock, 62)
    assert issubclass(shifted, FixedClock)
    assert shifted(2026, 3, 4, 5, 6, 7) == datetime(2026, 3, 4, 5, 6, 7)
    assert shifted.fromisoformat("2026-03-04T05:06:07") == datetime(2026, 3, 4, 5, 6, 7)
    assert shifted(2026, 1, 1) + timedelta(days=1) == datetime(2026, 1, 2)
    assert shifted(2026, 1, 1, 8, 30).strftime("%H:%M") == "08:30"


# --- apply ------------------------------------------------------------------------------------

PROBE = """\
import datetime, os, sys
before = datetime.datetime.now(datetime.UTC)
import qa_clock_shim
qa_clock_shim.apply(os.environ)
after = datetime.datetime.now(datetime.UTC)
print(round((after - before).total_seconds()))
"""


def shim_in(folder: Path) -> Path:
    """Copy the shim into ``folder`` under the name the install gives it."""
    folder.mkdir(parents=True, exist_ok=True)
    copy = folder / "qa_clock_shim.py"
    copy.write_text(SHIM.read_text(encoding="utf-8"), encoding="utf-8")
    return folder


def python(
    code: str, folder: Path, offset: str | None, *args: str
) -> subprocess.CompletedProcess[str]:
    """Run ``code`` in a new interpreter that finds the shim in ``folder``."""
    env = {**os.environ, "PYTHONPATH": str(folder)}
    env.pop(OFFSET_VARIABLE, None)
    if offset is not None:
        env[OFFSET_VARIABLE] = offset
    return subprocess.run(
        [sys.executable, "-c", code, *args], env=env, capture_output=True, text=True, check=False
    )


@pytest.mark.parametrize(("offset", "seconds"), [("62", "62"), ("1", "1"), ("3600", "3600")])
def test_apply_moves_the_clock_ahead_by_the_offset(
    tmp_path: Path, offset: str, seconds: str
) -> None:
    done = python(PROBE, shim_in(tmp_path / "site"), offset)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == seconds


@pytest.mark.parametrize("offset", [None, "", "0"])
def test_apply_leaves_the_clock_alone_without_an_offset(tmp_path: Path, offset: str | None) -> None:
    done = python(PROBE, shim_in(tmp_path / "site"), offset)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "0"


@pytest.mark.parametrize("offset", [None, "", "0"])
def test_apply_in_process_does_nothing_without_an_offset(offset: str | None) -> None:
    import datetime

    before = datetime.datetime
    environ = {} if offset is None else {OFFSET_VARIABLE: offset}
    apply(environ)
    assert datetime.datetime is before


@pytest.mark.parametrize("offset", ["abc", "-5", "1.5", "1e3", "62s", "٦٢"])
def test_apply_refuses_an_offset_that_is_not_a_whole_number_above_zero(offset: str) -> None:
    import datetime

    before = datetime.datetime
    with pytest.raises(ValueError, match=r".+"):
        apply({OFFSET_VARIABLE: offset})
    assert datetime.datetime is before


# --- install_clock_shim -----------------------------------------------------------------------


def test_install_clock_shim_copies_the_module_and_writes_the_pth_file(tmp_path: Path) -> None:
    site = tmp_path / "site-packages"
    site.mkdir()
    install_clock_shim(site)
    assert (site / "qa_clock_shim.py").read_text(encoding="utf-8") == SHIM.read_text(
        encoding="utf-8"
    )
    assert (site / "qa_clock_shim.pth").read_text(encoding="utf-8").strip() == PTH_LINE


def test_a_python_that_reads_the_site_folder_starts_with_the_clock_moved(tmp_path: Path) -> None:
    site = tmp_path / "site-packages"
    site.mkdir()
    install_clock_shim(site)
    code = (
        "import datetime, site, sys\n"
        "before = datetime.datetime.now(datetime.UTC)\n"
        "site.addsitedir(sys.argv[1])\n"
        "after = datetime.datetime.now(datetime.UTC)\n"
        "print(round((after - before).total_seconds()))\n"
    )
    done = python(code, tmp_path / "nothing", "62", str(site))
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "62"


# --- install_tq installs the shim -------------------------------------------------------------

FAKE_UV = """\
#!{python}
import os
from pathlib import Path

for name in os.environ.get("FAKE_UV_PYTHONS", "").split():
    folder = Path(os.environ["UV_TOOL_DIR"]) / "tq" / "lib" / name / "site-packages"
    folder.mkdir(parents=True)
    (folder / "tq").mkdir()
    (folder / "tq" / "config.toml").write_text(
        "busy_timeout_seconds = 5        # how long to wait\\n"
        "reminder_busy_timeout_seconds = 0.2   # reminder\\n"
    )
"""


def fake_uv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pythons: str) -> None:
    """Put a ``uv`` on PATH that makes a ``site-packages`` folder for each name in ``pythons``."""
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir()
    fake_command(bin_dir / "uv", FAKE_UV)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FAKE_UV_PYTHONS", pythons)


def test_install_tq_installs_the_shim_in_the_site_packages_of_the_tool(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_uv(tmp_path, monkeypatch, "python3.12")
    root = tmp_path / "root"
    assert install_tq(tmp_path, root) == root / "bin" / "tq"
    site = root / "tools" / "tq" / "lib" / "python3.12" / "site-packages"
    assert (site / "qa_clock_shim.py").is_file()
    assert (site / "qa_clock_shim.pth").read_text(encoding="utf-8").strip() == PTH_LINE


@pytest.mark.parametrize(("pythons", "found"), [("", 0), ("python3.11 python3.12", 2)])
def test_install_tq_refuses_a_tool_without_exactly_one_site_packages_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, pythons: str, found: int
) -> None:
    fake_uv(tmp_path, monkeypatch, pythons)
    root = tmp_path / "root"
    message = f"{root}: expected one site-packages folder in the installed tool, found {found}"
    with pytest.raises(SandboxError, match=re.escape(message)):
        install_tq(tmp_path, root)


# --- @advance ---------------------------------------------------------------------------------

OFFSET_TQ = """\
#!{python}
import os, sys

with open("LOGPATH", "a") as log:
    offset = os.environ.get("QA_CLOCK_OFFSET_SECONDS", "unset")
    log.write(" ".join(sys.argv[1:]) + " " + offset + "\\n")
if sys.argv[1:] == ["clock"]:
    print(os.environ.get("QA_CLOCK_OFFSET_SECONDS", "unset"))
"""


@pytest.fixture
def offset_tq(tmp_path: Path) -> Path:
    """A fake ``tq`` that prints, and logs to ``tmp_path / "log"``, the offset it was given."""
    source = OFFSET_TQ.replace("LOGPATH", str(tmp_path / "log"))
    return fake_command(tmp_path / "fake-tq", source)


def test_advance_sets_the_offset_of_every_later_command_and_several_add_up() -> None:
    parsed = scenario("$ tq a\n@advance 62\n$ tq b\n@advance 124\n$ tq c\n$ tq d\n")
    assert [command.clock_offset for command in parsed.commands] == [0, 62, 186, 186]


def test_advance_before_the_first_command_applies_to_it() -> None:
    parsed = scenario("@advance 5\n$ tq a\n$ tq b\n")
    assert [command.clock_offset for command in parsed.commands] == [5, 5]


@pytest.mark.parametrize("value", ["0", "-3", "1.5", "x", "", "62 seconds", "٦٢"])
def test_advance_refuses_a_value_that_is_not_a_whole_number_above_zero(value: str) -> None:
    with pytest.raises(ScenarioError, match=r"t\.md:2: unknown directive or bad value"):
        scenario(f"@advance {value}\n$ tq a\n")


def test_each_command_gets_the_offset_in_force_for_it(offset_tq: Path, tmp_path: Path) -> None:
    text = "$ tq clock\nunset\n@advance 62\n$ tq clock\n62\n@advance 38\n$ tq clock\n100\n"
    result = run_one(text, offset_tq, tmp_path)
    assert result.status == "PASS", result.message


def test_the_setup_of_a_database_runs_at_offset_zero(offset_tq: Path, tmp_path: Path) -> None:
    run_one("@db new\n@advance 62\n$ tq clock\n62\n", offset_tq, tmp_path)
    assert (tmp_path / "log").read_text().splitlines() == ["list unset", "clock 62"]


def test_explore_gives_each_command_its_offset(offset_tq: Path, tmp_path: Path) -> None:
    lines = explore(
        scenario("$ tq clock\n@advance 62\n$ tq clock\n"), offset_tq, tmp_path / "w", 20
    )
    assert lines == [
        "## QA-001 T",
        "$ tq clock",
        "unset",
        "[exit 0]",
        "$ tq clock",
        "62",
        "[exit 0]",
    ]


# --- build_env --------------------------------------------------------------------------------


def test_build_env_sets_the_offset_variable_above_zero(tmp_path: Path) -> None:
    env = build_env(tmp_path, tmp_path / "data", {}, clock_offset=62)
    assert env["QA_CLOCK_OFFSET_SECONDS"] == "62"


@pytest.mark.parametrize("arguments", [{}, {"clock_offset": 0}])
def test_build_env_leaves_the_offset_variable_out_at_zero(
    tmp_path: Path, arguments: dict[str, int]
) -> None:
    assert "QA_CLOCK_OFFSET_SECONDS" not in build_env(tmp_path, tmp_path / "data", {}, **arguments)


@pytest.mark.parametrize("name", ["QA_CLOCK_OFFSET_SECONDS", "QA_ANYTHING"])
def test_build_env_refuses_a_scenario_variable_with_the_qa_prefix(
    tmp_path: Path, name: str
) -> None:
    with pytest.raises(SandboxError, match=f"a scenario may not set {name}"):
        build_env(tmp_path, tmp_path / "data", {name: "5"})


def test_a_scenario_cannot_set_the_clock_with_env(offset_tq: Path, tmp_path: Path) -> None:
    text = "$ tq clock\nunset\n@env QA_CLOCK_OFFSET_SECONDS=5\n$ tq clock\nunset\n"
    result = run_one(text, offset_tq, tmp_path)
    assert result.status == "FAIL"
    assert "may not set QA_CLOCK_OFFSET_SECONDS" in result.message


# --- the fitness tests of ADR-28 --------------------------------------------------------------


def unmapped_clock_readers(sources: dict[str, str], areas: Areas) -> list[str]:
    """The paths in ``sources`` that read the wall clock and map to no slow area.

    A probe scenario tagged with every slow area is picked by ``select`` only when the
    path maps to one of them (a path no rule covers selects everything, so that counts as
    unmapped).
    """
    probe = [Scenario("QA-900", "probe", list(areas.slow), "t.md", 1)]
    unmapped = []
    for path, source in sources.items():
        if not clock_reads(source):
            continue
        picked = select([path], probe, areas)
        mapped = picked.ids == ["QA-900"] and not any(
            "is not in areas.json" in reason for reason in picked.reasons
        )
        if not mapped:
            unmapped.append(path)
    return unmapped


SAMPLE_AREAS = Areas(
    {"src/tq/cli/**": ["real-clock"], "src/tq/other.py": ["add"], "src/tq/quiet.py": []},
    {},
    ["smoke"],
    {},
    slow=["real-clock"],
)
SAMPLE_READ = "from datetime import UTC, datetime\nnow = datetime.now(UTC)\n"


def test_a_clock_read_in_a_file_mapped_to_a_slow_area_is_accepted() -> None:
    assert unmapped_clock_readers({"src/tq/cli/x.py": SAMPLE_READ}, SAMPLE_AREAS) == []


@pytest.mark.parametrize("path", ["src/tq/other.py", "src/tq/quiet.py", "src/tq/new_module.py"])
def test_a_clock_read_in_a_file_mapped_to_no_slow_area_is_found(path: str) -> None:
    assert unmapped_clock_readers({path: SAMPLE_READ}, SAMPLE_AREAS) == [path]


def test_a_file_without_a_clock_read_needs_no_slow_area() -> None:
    assert unmapped_clock_readers({"src/tq/other.py": "x = 1\n"}, SAMPLE_AREAS) == []


def test_without_any_slow_area_every_clock_read_is_unmapped() -> None:
    areas = Areas({"src/tq/cli/**": ["real-clock"]}, {}, [], {})
    assert unmapped_clock_readers({"src/tq/cli/x.py": SAMPLE_READ}, areas) == ["src/tq/cli/x.py"]


def test_every_clock_read_in_tq_is_a_now_call_the_shim_moves() -> None:
    """Fitness test 1: the shim replaces ``datetime.datetime.now`` and nothing else."""
    reads = {
        str(p.relative_to(REPO)): clock_reads(p.read_text()) for p in sorted(SRC.rglob("*.py"))
    }
    other = {path: names for path, names in reads.items() if set(names) - {"now"}}
    assert other == {}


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
