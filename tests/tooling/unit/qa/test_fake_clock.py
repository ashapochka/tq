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
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from qa_lib import clock_shim
from qa_lib.clock_directive import read_clock
from qa_lib.clock_shim import AT_VARIABLE, OFFSET_VARIABLE, apply, pinned_datetime, shifted_datetime
from qa_lib.explore import explore
from qa_lib.files import install_clock_shim, install_tq
from qa_lib.locations import SandboxError
from qa_lib.model import ScenarioError
from qa_lib.sandbox import build_env
from qa_lib.selection import Areas
from qa_lib.transcript import parse_scenarios
from support.qa_checks import unmapped_clock_readers
from support.qa_fakes import fake_command, run_one, scenario

REPO = Path(__file__).resolve().parents[4]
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
at = os.environ.get("QA_CLOCK_AT_SECONDS", "unset")
with open("LOGPATH.at", "a") as log:
    log.write(" ".join(sys.argv[1:]) + " " + at + "\\n")
if sys.argv[1:] == ["clock"]:
    print(os.environ.get("QA_CLOCK_OFFSET_SECONDS", "unset"))
if sys.argv[1:] == ["at"]:
    print(at)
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


# --- the pinned clock (ADR-43, qa-exact-clock) ------------------------------------------------


def unix(year: int, month: int, day: int, hour: int = 0, minute: int = 0, second: int = 0) -> int:
    """The Unix seconds of a UTC moment."""
    return int(datetime(year, month, day, hour, minute, second, tzinfo=UTC).timestamp())


NINE_AM_UTC = unix(2026, 11, 24, 9, 0)  # 2026-11-24 09:00:00 UTC
GOOD = "@clock 2026-11-24 09:00\n$ tq a\n"


def clock_ats(text: str) -> list[int | None]:
    return [command.clock_at for command in scenario(text).commands]


# --- read_clock -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "zone", "expected"),
    [
        ("2026-11-24 09:00", None, NINE_AM_UTC),
        ("2026-11-24 09:00:30", None, NINE_AM_UTC + 30),
        ("2026-11-24 09:00", "", NINE_AM_UTC),
        ("2026-11-24 09:00", "UTC", NINE_AM_UTC),
        ("2026-11-24 09:00", "Asia/Tokyo", NINE_AM_UTC - 9 * 3600),
        ("2026-03-29 03:30", "Europe/Berlin", unix(2026, 3, 29, 1, 30)),
        ("2026-10-24 23:30", "Europe/Berlin", unix(2026, 10, 24, 21, 30)),
        ("1999-12-31 23:59:59", None, unix(1999, 12, 31, 23, 59, 59)),
    ],
)
def test_read_clock_gives_unix_seconds_of_the_time_in_the_zone(
    value: str, zone: str | None, expected: int
) -> None:
    assert read_clock(value, zone) == expected


@pytest.mark.parametrize(
    ("value", "zone"),
    [
        ("2026-13-01 09:00", None),
        ("2026-02-30 09:00", None),
        ("2026-11-24 24:00", None),
        ("2026-11-24 09:60", None),
        ("2026-11-24 9:00", None),
        ("2026-11-24T09:00", None),
        ("2026-11-2409:00", None),
        ("2026-11-24 09:00:00:00", None),
        ("2026-11-24", None),
        ("09:00", None),
        ("", None),
        ("2026-11-24 09:00", "Nowhere/Land"),
        ("2026-11-24 09:00", "EST5EDT4,M3.2.0,M11.1.0"),
        ("2026-03-29 02:30", "Europe/Berlin"),
        ("2026-10-25 02:30", "Europe/Berlin"),
        ("1969-12-31 23:59:59", None),
        ("1970-01-01 08:59", "Asia/Tokyo"),
    ],
)
def test_read_clock_gives_none_for_a_bad_value_zone_gap_or_fold(
    value: str, zone: str | None
) -> None:
    """A bad value, an unreadable zone, a gap or a fold is None (ADR-43, D1)."""
    assert read_clock(value, zone) is None


# --- @clock -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("$ tq a\n@clock 2026-11-24 09:00\n$ tq b\n$ tq c\n", [None, NINE_AM_UTC, NINE_AM_UTC]),
        ("$ tq a\n@clock 2026-11-24 09:00:30\n$ tq b\n", [None, NINE_AM_UTC + 30]),
        ("@clock 2026-11-24 09:00\n$ tq a\n", [NINE_AM_UTC]),
    ],
)
def test_clock_sets_the_instant_of_every_later_command(
    text: str, expected: list[int | None]
) -> None:
    assert clock_ats(text) == expected


def test_clock_reads_the_time_in_the_zone_set_before_it() -> None:
    assert clock_ats("@env TZ=Asia/Tokyo\n" + GOOD) == [NINE_AM_UTC - 9 * 3600]


def test_clock_reads_the_zone_in_force_at_its_line_even_after_the_first_command() -> None:
    text = "$ tq a\n@env TZ=Asia/Tokyo\n@clock 2026-11-24 09:00\n$ tq b\n"
    assert clock_ats(text) == [None, NINE_AM_UTC - 9 * 3600]


def test_a_zone_set_after_the_clock_does_not_move_the_instant() -> None:
    text = "@clock 2026-11-24 09:00\n$ tq a\n@env TZ=Asia/Tokyo\n$ tq b\n"
    assert clock_ats(text) == [NINE_AM_UTC, NINE_AM_UTC]


def test_clock_without_a_zone_or_with_an_empty_one_reads_utc() -> None:
    assert clock_ats(GOOD) == [NINE_AM_UTC]
    assert clock_ats("@env TZ=\n" + GOOD) == [NINE_AM_UTC]


@pytest.mark.parametrize(
    "value",
    [
        "2026-13-01 09:00",
        "2026-11-24 24:00",
        "2026-11-24 9:00",
        "2026-11-24T09:00",
        "2026-11-2409:00",
        "2026-11-24 09:00:00:00",
        "2026-11-24",
    ],
)
def test_clock_refuses_a_bad_date_or_time(value: str) -> None:
    """A bad date or time format is refused; the good-value twin is
    test_clock_sets_the_instant_of_every_later_command, above."""
    with pytest.raises(ScenarioError, match=r"t\.md:2: unknown directive or bad value"):
        scenario(f"@clock {value}\n$ tq a\n")


@pytest.mark.parametrize("zone", ["Nowhere/Land", "EST5EDT4,M3.2.0,M11.1.0"])
def test_clock_refuses_a_zone_zoneinfo_cannot_read(zone: str) -> None:
    """A zone zoneinfo cannot read is refused; the good-value twin is
    test_clock_reads_the_time_in_the_zone_set_before_it, above."""
    with pytest.raises(ScenarioError, match=r"t\.md:3: unknown directive or bad value"):
        scenario(f"@env TZ={zone}\n@clock 2026-11-24 09:00\n$ tq a\n")


@pytest.mark.parametrize("value", ["2026-03-29 02:30", "2026-10-25 02:30"])
def test_clock_refuses_a_time_in_a_daylight_saving_gap_or_fold(value: str) -> None:
    """A time in a daylight saving gap or fold is refused; the good-value twin is
    test_clock_accepts_a_time_beside_a_gap_and_a_fold, below."""
    with pytest.raises(ScenarioError, match=r"t\.md:3: unknown directive or bad value"):
        scenario(f"@env TZ=Europe/Berlin\n@clock {value}\n$ tq a\n")


def test_clock_accepts_a_time_beside_a_gap_and_a_fold() -> None:
    """The good-value twin of the refusals: Berlin, just outside the gap and the fold."""
    zone = "@env TZ=Europe/Berlin\n"
    assert clock_ats(zone + "@clock 2026-03-29 03:30\n$ tq a\n") == [unix(2026, 3, 29, 1, 30)]
    assert clock_ats(zone + "@clock 2026-10-24 23:30\n$ tq a\n") == [unix(2026, 10, 24, 21, 30)]


def test_a_later_clock_earlier_than_the_first_sets_the_clock_back() -> None:
    text = "@clock 2026-11-24 09:00\n$ tq a\n@clock 2026-11-23 09:00\n$ tq b\n"
    first, second = clock_ats(text)
    assert first == NINE_AM_UTC
    assert second == NINE_AM_UTC - 86400


def test_advance_after_a_clock_counts_from_the_clock_and_a_clock_resets_the_advance() -> None:
    parsed = scenario(
        "@advance 100\n$ tq a\n@clock 2026-11-24 09:00\n$ tq b\n@advance 60\n$ tq c\n"
        "@clock 2026-11-24 10:00\n$ tq d\n"
    )
    assert [command.clock_offset for command in parsed.commands] == [100, 0, 60, 0]
    assert [command.clock_at for command in parsed.commands] == [
        None,
        NINE_AM_UTC,
        NINE_AM_UTC,
        NINE_AM_UTC + 3600,
    ]


def test_a_new_heading_resets_the_clock() -> None:
    text = "## QA-001 A [x]\n@clock 2026-11-24 09:00\n$ tq a\n## QA-002 B [x]\n$ tq b\n"
    first, second = parse_scenarios(text, "t.md")
    assert [c.clock_at for c in first.commands] == [NINE_AM_UTC]
    assert [c.clock_at for c in second.commands] == [None]


# --- pinned_datetime --------------------------------------------------------------------------


class Ticker:
    """A fake ``time.monotonic`` that gives the next value on each call."""

    def __init__(self, *values: float) -> None:
        self.values = list(values)

    def monotonic(self) -> float:
        return self.values.pop(0)


def fake_time(monkeypatch: pytest.MonkeyPatch, *values: float) -> None:
    monkeypatch.setattr(clock_shim, "time", SimpleNamespace(monotonic=Ticker(*values).monotonic))


def test_the_variable_of_the_pinned_instant_is_named_in_the_design() -> None:
    assert AT_VARIABLE == "QA_CLOCK_AT_SECONDS"


def test_the_first_reading_of_a_pinned_clock_is_exactly_the_instant(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_time(monkeypatch, 500.0)
    pinned = pinned_datetime(FixedClock, NINE_AM_UTC)
    assert pinned.now(UTC) == datetime(2026, 11, 24, 9, 0, 0, tzinfo=UTC)


def test_a_later_reading_adds_the_real_time_since_the_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_time(monkeypatch, 500.0, 507.0, 600.0)
    pinned = pinned_datetime(FixedClock, NINE_AM_UTC)
    assert pinned.now(UTC) == datetime(2026, 11, 24, 9, 0, 0, tzinfo=UTC)
    assert pinned.now(UTC) == datetime(2026, 11, 24, 9, 0, 7, tzinfo=UTC)
    assert pinned.now(UTC) == datetime(2026, 11, 24, 9, 1, 40, tzinfo=UTC)


def test_a_pinned_reading_honours_the_zone_given_to_now(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_time(monkeypatch, 1.0)
    tokyo = ZoneInfo("Asia/Tokyo")
    reading = pinned_datetime(FixedClock, NINE_AM_UTC).now(tokyo)
    assert reading.tzinfo is tokyo
    assert (reading.year, reading.hour) == (2026, 18)


def test_a_pinned_clock_can_be_in_the_past(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_time(monkeypatch, 1.0)
    assert pinned_datetime(FixedClock, 0).now(UTC) == datetime(1970, 1, 1, tzinfo=UTC)


def test_a_pinned_datetime_leaves_the_base_class_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_time(monkeypatch, 1.0)
    pinned = pinned_datetime(FixedClock, NINE_AM_UTC)
    pinned.now(UTC)
    assert issubclass(pinned, FixedClock)
    assert FixedClock.now(UTC) == datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)
    assert pinned(2026, 3, 4, 5, 6, 7) == datetime(2026, 3, 4, 5, 6, 7)


# --- apply with the pinned instant ------------------------------------------------------------


def pinned_python(code: str, folder: Path, at: str) -> subprocess.CompletedProcess[str]:
    """Run ``code`` in a new interpreter that finds the shim in ``folder`` with the instant set."""
    env = {**os.environ, "PYTHONPATH": str(folder), AT_VARIABLE: at}
    env.pop(OFFSET_VARIABLE, None)
    return subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=False
    )


PINNED_PROBE = """\
import datetime, os, time
import qa_clock_shim
qa_clock_shim.apply(os.environ)
first = datetime.datetime.now(datetime.UTC)
time.sleep(0.3)
second = datetime.datetime.now(datetime.UTC)
print(int(first.timestamp()), first.microsecond, (second - first).total_seconds())
"""


def test_a_process_with_the_instant_set_reads_exactly_it_first_and_then_runs_on(
    tmp_path: Path,
) -> None:
    done = pinned_python(PINNED_PROBE, shim_in(tmp_path / "site"), str(NINE_AM_UTC))
    assert done.returncode == 0, done.stderr
    seconds, micro, gap = done.stdout.split()
    assert (int(seconds), int(micro)) == (NINE_AM_UTC, 0)
    assert 0.3 <= float(gap) < 60


@pytest.mark.parametrize("value", [None, ""])
def test_apply_in_process_does_nothing_without_an_instant(value: str | None) -> None:
    import datetime

    before = datetime.datetime
    apply({} if value is None else {AT_VARIABLE: value})
    assert datetime.datetime is before


@pytest.mark.parametrize("value", ["abc", "-5", "1.5", "1e3", "62s", "٦٢"])
def test_apply_refuses_an_instant_that_is_not_a_whole_number_of_at_least_zero(value: str) -> None:
    import datetime

    before = datetime.datetime
    message = f"QA_CLOCK_AT_SECONDS must be a whole number of at least 0, not '{value}'"
    with pytest.raises(ValueError, match=message):
        apply({AT_VARIABLE: value})
    assert datetime.datetime is before


@pytest.mark.parametrize("offset", ["62", "1"])
def test_apply_refuses_both_variables_set_at_once(offset: str) -> None:
    import datetime

    before = datetime.datetime
    message = "QA_CLOCK_AT_SECONDS and QA_CLOCK_OFFSET_SECONDS cannot both be set"
    with pytest.raises(ValueError, match=message):
        apply({AT_VARIABLE: str(NINE_AM_UTC), OFFSET_VARIABLE: offset})
    assert datetime.datetime is before


@pytest.mark.parametrize("offset", [None, "", "0"])
@pytest.mark.parametrize("at", ["0", str(NINE_AM_UTC)])
def test_apply_pins_the_clock_when_the_offset_is_not_set(
    monkeypatch: pytest.MonkeyPatch, at: str, offset: str | None
) -> None:
    import datetime

    monkeypatch.setattr(datetime, "datetime", datetime.datetime)  # restored after the test
    before = datetime.datetime
    environ = {AT_VARIABLE: at} if offset is None else {AT_VARIABLE: at, OFFSET_VARIABLE: offset}
    apply(environ)
    assert datetime.datetime is not before
    assert issubclass(datetime.datetime, before)
    assert datetime.datetime.now(UTC) == datetime.datetime.fromtimestamp(int(at), UTC)


@pytest.mark.parametrize("offset", [1, 3600])
def test_apply_moves_the_clock_ahead_in_process_when_only_the_offset_is_set(
    monkeypatch: pytest.MonkeyPatch, offset: int
) -> None:
    import datetime

    monkeypatch.setattr(datetime, "datetime", datetime.datetime)  # restored after the test
    before = datetime.datetime
    start = before.now(UTC)
    apply({OFFSET_VARIABLE: str(offset)})
    assert datetime.datetime is not before
    assert issubclass(datetime.datetime, before)
    ahead = (datetime.datetime.now(UTC) - start).total_seconds()
    assert offset <= ahead < offset + 60


# --- build_env with the instant ---------------------------------------------------------------


def test_build_env_sets_the_instant_variable_to_the_instant_plus_the_offset(tmp_path: Path) -> None:
    env = build_env(tmp_path, tmp_path / "data", {}, clock_offset=60, clock_at=NINE_AM_UTC)
    assert env["QA_CLOCK_AT_SECONDS"] == str(NINE_AM_UTC + 60)
    assert "QA_CLOCK_OFFSET_SECONDS" not in env


def test_build_env_sets_the_instant_variable_with_no_offset(tmp_path: Path) -> None:
    env = build_env(tmp_path, tmp_path / "data", {}, clock_at=NINE_AM_UTC)
    assert env["QA_CLOCK_AT_SECONDS"] == str(NINE_AM_UTC)
    assert "QA_CLOCK_OFFSET_SECONDS" not in env


def test_read_clock_accepts_the_epoch_itself() -> None:
    """Boundary guard: exactly 1970-01-01 00:00 UTC is accepted."""
    assert read_clock("1970-01-01 00:00", None) == 0


def test_build_env_sets_the_instant_variable_at_the_epoch(tmp_path: Path) -> None:
    """Boundary guard: an instant of 0 is set, not left out."""
    env = build_env(tmp_path, tmp_path / "data", {}, clock_at=0)
    assert env["QA_CLOCK_AT_SECONDS"] == "0"
    assert "QA_CLOCK_OFFSET_SECONDS" not in env


def test_clock_at_the_epoch_gives_its_commands_instant_zero() -> None:
    """Boundary guard: @clock 1970-01-01 00:00 gives clock_at 0."""
    assert clock_ats("@clock 1970-01-01 00:00\n$ tq a\n") == [0]


def test_build_env_without_an_instant_sets_no_instant_variable(tmp_path: Path) -> None:
    env = build_env(tmp_path, tmp_path / "data", {}, clock_offset=62)
    assert "QA_CLOCK_AT_SECONDS" not in env
    assert env["QA_CLOCK_OFFSET_SECONDS"] == "62"


def test_build_env_refuses_the_instant_variable_in_a_scenario(tmp_path: Path) -> None:
    with pytest.raises(SandboxError, match="a scenario may not set QA_CLOCK_AT_SECONDS"):
        build_env(tmp_path, tmp_path / "data", {"QA_CLOCK_AT_SECONDS": "5"})


# --- each command gets its instant ------------------------------------------------------------


def test_each_command_gets_the_instant_in_force_for_it(offset_tq: Path, tmp_path: Path) -> None:
    text = (
        "$ tq at\nunset\n@clock 2026-11-24 09:00\n$ tq at\n"
        f"{NINE_AM_UTC}\n@advance 60\n$ tq at\n{NINE_AM_UTC + 60}\n"
        f"@clock 2026-11-24 10:00\n$ tq at\n{NINE_AM_UTC + 3600}\n"
    )
    result = run_one(text, offset_tq, tmp_path)
    assert result.status == "PASS", result.message


def test_the_setup_of_a_database_gets_no_instant(offset_tq: Path, tmp_path: Path) -> None:
    run_one(f"@db new\n@clock 2026-11-24 09:00\n$ tq at\n{NINE_AM_UTC}\n", offset_tq, tmp_path)
    assert (tmp_path / "log.at").read_text().splitlines() == ["list unset", f"at {NINE_AM_UTC}"]


def test_explore_gives_each_command_its_instant(offset_tq: Path, tmp_path: Path) -> None:
    lines = explore(
        scenario("$ tq at\n@clock 2026-11-24 09:00\n$ tq at\n"), offset_tq, tmp_path / "w", 20
    )
    assert lines == [
        "## QA-001 T",
        "$ tq at",
        "unset",
        "[exit 0]",
        "$ tq at",
        str(NINE_AM_UTC),
        "[exit 0]",
    ]
