"""Tests of the sampler (``sampler``, design D6): the subjects, the picks, the Lead's stretches.

Rows are built as the cost ledger and the run times hold them: every cell a string.
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from team_lib import kinds, pricing, sampler
from team_lib.csvfile import Row
from team_lib.ledger import HEADER as LEDGER_HEADER
from team_lib.sampler import Stretch
from team_lib.times import AGENT_TIMES_HEADER
from team_support.lead_lines import Line, asst, use
from team_support.transcript_files import prices_file, project, write_jsonl

RULES = kinds.kind_rules({"workflow tasks": "steps.py"})


def run_row(run_id: str, agent: str, change: str, cost: str = "1", date: str = "2026-12-02") -> Row:
    row = dict.fromkeys(LEDGER_HEADER, "0")
    row.update(run_id=run_id, date=date, change=change, agent=agent, cost_usd=cost)
    return row


def time_row(run_id: str, minutes: str, agent: str = "dev", change: str = "c") -> Row:
    row = dict.fromkeys(AGENT_TIMES_HEADER, "")
    row.update(run_id=run_id, agent=agent, change=change, minutes=minutes)
    return row


def role_runs(role: str, changes: list[str], date: str = "2026-12-02") -> list[Row]:
    return [run_row(f"r{i}", role, change, date=date) for i, change in enumerate(changes)]


# --- subjects ------------------------------------------------------------------


def test_a_role_in_four_changes_is_a_subject_and_in_three_is_not() -> None:
    runs = role_runs("four", ["a", "b", "c", "d"]) + role_runs("three", ["a", "b", "c"])
    assert sampler.subjects(runs, "2026-12-01") == ["four"]


def test_several_runs_in_one_change_count_as_one_change() -> None:
    runs = role_runs("many", ["a", "a", "a", "b", "c"])
    assert sampler.subjects(runs, "2026-12-01") == []


def test_only_the_runs_since_the_date_count() -> None:
    runs = role_runs("old", ["a", "b", "c"]) + role_runs("old", ["d"], date="2026-11-30")
    assert sampler.subjects(runs, "2026-12-01") == []
    assert sampler.subjects(runs, "2026-11-30") == ["old"]


def test_the_minimum_is_a_parameter() -> None:
    runs = role_runs("two", ["a", "b"])
    assert sampler.subjects(runs, "2026-12-01", minimum=2) == ["two"]
    assert sampler.subjects(runs, "2026-12-01") == []


def test_adhoc_session_and_retro_names_are_not_changes() -> None:
    runs = role_runs("mixed", ["a", "b", "c", "adhoc", "session", "retro-08", "retro-9"])
    assert sampler.subjects(runs, "2026-12-01") == []
    assert sampler.subjects(role_runs("mixed", ["a", "b", "c", "d", "adhoc"]), "2026-12-01") == [
        "mixed"
    ]


def test_subjects_lists_every_qualifying_role() -> None:
    runs = role_runs("x", ["a", "b", "c", "d"]) + role_runs("y", ["a", "b", "c", "d"])
    assert sorted(sampler.subjects(runs, "2026-12-01")) == ["x", "y"]


# --- picks ---------------------------------------------------------------------


def rows_of(spec: dict[str, tuple[str, str]], role: str = "dev") -> tuple[list[Row], list[Row]]:
    """Runs and times from ``{run id: (cost, minutes)}``, plus a costlier run of another role."""
    runs = [run_row(run_id, role, "c", cost) for run_id, (cost, _) in spec.items()]
    times = [time_row(run_id, minutes) for run_id, (_, minutes) in spec.items()]
    runs.append(run_row("other-run", "someone-else", "c", "99"))
    times.append(time_row("other-run", "999", "someone-else"))
    return runs, times


def test_each_reason_picks_its_run_and_a_double_pick_is_joined_by_plus() -> None:
    runs, times = rows_of(
        {
            "a": ("9", "1"),  # the costliest
            "b": ("1", "40"),  # the longest, and over its box
            "c": ("5", "2"),  # the median cost
            "d": ("3", "30"),  # over its box only
            "e": ("7", "3"),
        }
    )
    got = sampler.picks(runs, times, "dev", {"dev": 20, "other": 20})
    assert got == [
        ("a", "costliest"),
        ("b", "longest+overrun"),
        ("d", "overrun"),
        ("c", "median"),
    ]


def test_the_costliest_and_longest_run_is_listed_once() -> None:
    runs, times = rows_of({"x": ("9", "30"), "y": ("1", "1"), "z": ("5", "2")})
    got = sampler.picks(runs, times, "dev", {"dev": 100, "other": 100})
    assert got == [("x", "costliest+longest"), ("z", "median")]


def test_a_run_at_its_time_box_is_not_an_overrun() -> None:
    runs, times = rows_of({"x": ("9", "1"), "y": ("1", "20"), "z": ("5", "2")})
    got = sampler.picks(runs, times, "dev", {"dev": 20, "other": 1})
    assert ("y", "overrun") not in got
    assert ("y", "longest") in got


def test_a_role_without_a_time_box_uses_the_other_box() -> None:
    runs, times = rows_of({"x": ("9", "1"), "y": ("1", "25"), "z": ("5", "2")})
    got = sampler.picks(runs, times, "dev", {"other": 20})
    assert ("y", "longest+overrun") in got


def test_the_cap_of_five_cuts_the_overruns_longest_first() -> None:
    runs, times = rows_of(
        {
            "r1": ("7", "1"),
            "r2": ("6", "100"),
            "r3": ("5", "50"),
            "r4": ("4", "1"),
            "r5": ("3", "40"),
            "r6": ("2", "30"),
            "r7": ("1", "20"),
        }
    )
    got = sampler.picks(runs, times, "dev", {"dev": 10, "other": 10})
    assert got == [
        ("r1", "costliest"),
        ("r2", "longest+overrun"),
        ("r3", "overrun"),
        ("r5", "overrun"),
        ("r4", "median"),
    ]


def test_the_cap_is_a_parameter() -> None:
    runs, times = rows_of({"x": ("9", "30"), "y": ("1", "1"), "z": ("5", "2")})
    got = sampler.picks(runs, times, "dev", {"dev": 100, "other": 100}, top=1)
    assert len(got) == 1


# --- the Lead's stretches --------------------------------------------------------


def base_at(day: int) -> datetime:
    return datetime(2026, 12, day, 10, 0, 0, tzinfo=UTC)


def at(day: int, sec: int) -> datetime:
    return base_at(day) + timedelta(seconds=sec)


def billed(
    sec: int, msg_id: str, model: str, tokens: int, *blocks: dict[str, object], day: int = 1
) -> Line:
    line = asst(sec, *blocks, base=base_at(day))
    message = line["message"]
    assert isinstance(message, dict)
    message["id"] = msg_id
    message["model"] = model
    message["usage"] = {"input_tokens": tokens, "output_tokens": 0}
    return line


def g1(call_id: str, change: str) -> dict[str, object]:
    command = f"uv run python scripts/team/notify.py send --title 'G1: {change}' --text 'x'"
    return use(call_id, "Bash", command=command)


def read(call_id: str) -> dict[str, object]:
    return use(call_id, "Read", file_path="/x")


def stretches(tmp_path: Path, sessions: dict[str, list[Line]], top: int = 3) -> list[Stretch]:
    home = tmp_path / "home"
    for session, lines in sessions.items():
        write_jsonl(project(home) / f"{session}.jsonl", list(lines))
    prices = pricing.load_prices(prices_file(tmp_path))
    return sampler.lead_stretches(project(home), "2026-12-01", top=top, prices=prices, rules=RULES)


def two_sessions() -> dict[str, list[Line]]:
    return {
        "aaaa": [
            billed(0, "m1", "big", 1_000_000, g1("g1a", "alpha")),
            billed(60, "m2", "big", 1_000_000, read("r1")),
            billed(120, "m3", "big", 500_000, read("r2")),
        ],
        "bbbb": [
            billed(0, "m4", "mystery", 1_000_000, g1("g1b", "beta")),
            billed(30, "m5", "big", 500_000, read("r3")),
        ],
    }


def test_the_costliest_three_stretches_come_first_costliest_first(tmp_path: Path) -> None:
    got = stretches(tmp_path, two_sessions())
    assert [(s.session, s.change, s.phase) for s in got] == [
        ("aaaa", "alpha", "BUILD"),
        ("aaaa", "alpha", "PROPOSE"),
        ("bbbb", "beta", "BUILD"),
    ]
    assert [s.cost for s in got] == [pytest.approx(6.0), pytest.approx(4.0), pytest.approx(2.0)]


def test_a_stretch_runs_from_its_first_call_to_its_last(tmp_path: Path) -> None:
    first = stretches(tmp_path, two_sessions())[0]
    assert first == Stretch("aaaa", at(1, 60), at(1, 120), "alpha", "BUILD", first.cost)


def test_a_stretch_of_one_call_starts_and_ends_at_it(tmp_path: Path) -> None:
    second = stretches(tmp_path, two_sessions())[1]
    assert (second.start, second.end) == (at(1, 0), at(1, 0))


def test_a_stretch_with_an_unknown_cost_sorts_last(tmp_path: Path) -> None:
    got = stretches(tmp_path, two_sessions(), top=4)
    assert [(s.session, s.change, s.phase, s.cost is None) for s in got][-1] == (
        "bbbb",
        "beta",
        "PROPOSE",
        True,
    )
    assert len(got) == 4


def test_a_stretch_of_a_change_spans_its_calls_around_another_change(tmp_path: Path) -> None:
    agent = use("a1", "Agent", description="[beta] x", prompt="x")
    back = use("a2", "Agent", description="[alpha] y", prompt="y")
    session = [
        billed(0, "m1", "big", 1_000_000, g1("g1a", "alpha")),
        billed(60, "m2", "big", 1_000_000, read("r1")),
        billed(120, "m3", "big", 1_000_000, agent),
        billed(180, "m4", "big", 1_000_000, back),
    ]
    got = stretches(tmp_path, {"aaaa": session}, top=10)
    build = next(s for s in got if (s.change, s.phase) == ("alpha", "BUILD"))
    assert (build.start, build.end) == (at(1, 60), at(1, 180))
    assert build.cost == pytest.approx(8.0)


def test_a_session_before_the_date_has_no_stretch(tmp_path: Path) -> None:
    old = [billed(0, "m1", "big", 1_000_000, g1("g1a", "alpha"), day=1)]
    old[0]["timestamp"] = "2026-11-20T10:00:00.000Z"
    assert stretches(tmp_path, {"aaaa": old}) == []


def test_no_session_gives_no_stretch(tmp_path: Path) -> None:
    assert stretches(tmp_path, {}) == []
