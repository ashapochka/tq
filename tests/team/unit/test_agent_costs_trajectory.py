"""Tests of the ``trajectory`` and ``sample`` actions of the agent cost script (D5, D6).

Kept apart from ``test_agent_costs.py``. The records are written under ``tmp_path`` and named
by the hidden options; the condensing and the picking themselves are in
``test_trajectory.py`` and ``test_sample.py``.
"""

from pathlib import Path

import pytest

import agent_costs as script
from team_lib import csvfile, ledger, times
from team_lib.csvfile import Row
from team_support.lead_lines import Line, asst, use
from team_support.transcript_files import (
    REPO,
    add_session,
    add_subagent,
    prices_file,
    project,
)

PROFILE = """\
## Scripts

- gate command: `uv run python scripts/gates.py`
- review diff: `scripts/show_diff.py`
- workflow tasks: `scripts/wf.py`
- agent costs and work: `scripts/team/costs.py`
"""
KPIS = Path(__file__).resolve().parents[1] / "fixtures" / "team-records" / "kpis.md"
NO_RUN_USAGE = "trajectory needs RUN_ID or --session, --from and --to"


def answer(sec: float, call_id: str, text: str) -> Line:
    block = {"type": "tool_result", "tool_use_id": call_id, "content": text}
    stamp = asst(sec)["timestamp"]
    return {"type": "user", "timestamp": stamp, "message": {"role": "user", "content": [block]}}


def read_call(sec: float, call_id: str, path: str) -> list[Line]:
    return [asst(sec, use(call_id, "Read", file_path=path)), answer(sec, call_id, "hello")]


def ledger_row(run_id: str, agent: str = "code-reviewer", change: str = "ch1") -> Row:
    row = dict.fromkeys(ledger.HEADER, "0")
    row.update(run_id=run_id, date="2026-12-02", change=change, agent=agent, cost_usd="1.000000")
    return row


def options(tmp_path: Path) -> list[str]:
    return [
        "--repo", str(REPO), "--home", str(tmp_path),
        "--ledger", str(tmp_path / "runs.csv"),
        "--agent-times", str(tmp_path / "agent-times.csv"),
        "--kpis", str(KPIS),
        "--prices", str(prices_file(tmp_path)),
        "--profile", str(tmp_path / "profile.md"),
    ]  # fmt: skip


def setup_run(tmp_path: Path, run_id: str = "a1") -> list[str]:
    """A ledger with one run, and its transcript with two calls, a minute apart."""
    csvfile.write_rows(tmp_path / "runs.csv", ledger.HEADER, [ledger_row(run_id)])
    csvfile.write_rows(tmp_path / "agent-times.csv", times.AGENT_TIMES_HEADER, [])
    (tmp_path / "profile.md").write_text(PROFILE, encoding="utf-8")
    lines = [*read_call(0, "c1", "/a.py"), *read_call(60, "c2", "/b.py")]
    meta = {"agentType": "code-reviewer", "description": "[ch1] review"}
    add_subagent(tmp_path, "s1", run_id, meta, lines)
    return options(tmp_path)


CONDENSED = [
    "1 0.0 min Read /a.py 5 ok",
    "2 1.0 min Read /b.py 5 ok",
    "Summary: 2 calls (Read 2), 0 repeats, 0 errors, 1.0 min",
]


# --- trajectory ----------------------------------------------------------------


def test_trajectory_prints_the_condensed_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    assert script.main(["trajectory", "a1", *args]) == 0
    assert capsys.readouterr().out.splitlines() == CONDENSED


def test_trajectory_out_writes_the_lines_to_the_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    target = tmp_path / "pack" / "a1.txt"
    target.parent.mkdir()
    assert script.main(["trajectory", "a1", "--out", str(target), *args]) == 0
    assert target.read_text(encoding="utf-8").splitlines() == CONDENSED
    assert "Summary" not in capsys.readouterr().out


def test_trajectory_of_an_unknown_run_ends_with_status_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    assert script.main(["trajectory", "nope", *args]) == 2
    captured = capsys.readouterr()
    assert "trajectory: no run nope" in captured.out + captured.err


def test_trajectory_of_a_run_whose_transcript_is_gone_ends_with_status_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    csvfile.write_rows(
        tmp_path / "runs.csv", ledger.HEADER, [ledger_row("a1"), ledger_row("ghost")]
    )
    assert script.main(["trajectory", "ghost", *args]) == 3
    captured = capsys.readouterr()
    assert "trajectory: the transcript of ghost is gone" in captured.out + captured.err


def test_trajectory_with_an_unreadable_ledger_ends_with_status_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    (tmp_path / "runs.csv").unlink()
    (tmp_path / "runs.csv").mkdir()
    error = IsADirectoryError(21, "Is a directory", str(tmp_path / "runs.csv"))
    assert script.main(["trajectory", "a1", *args]) == 3
    captured = capsys.readouterr()
    assert f"cannot read the ledger: {error}" in captured.out + captured.err


def test_trajectory_out_to_an_unwritable_file_ends_with_status_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    target = tmp_path / "missing" / "a1.txt"
    error = FileNotFoundError(2, "No such file or directory", str(target))
    assert script.main(["trajectory", "a1", "--out", str(target), *args]) == 3
    captured = capsys.readouterr()
    assert f"cannot write {target}: {error}" in captured.out + captured.err


def test_trajectory_without_a_run_or_a_stretch_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    with pytest.raises(SystemExit) as stop:
        script.main(["trajectory", *args])
    assert stop.value.code == 2
    assert NO_RUN_USAGE in capsys.readouterr().err


@pytest.mark.parametrize(
    "given",
    [
        pytest.param(["--session", "s9"], id="a session alone"),
        pytest.param(["--session", "s9", "--from", "2026-12-01T10:00:00+00:00"], id="no end"),
        pytest.param(["--from", "2026-12-01T10:00:00+00:00", "--to", "2026-12-01T11:00:00+00:00"],
                     id="no session"),
    ],
)  # fmt: skip
def test_trajectory_with_part_of_a_stretch_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], given: list[str]
) -> None:
    args = setup_run(tmp_path)
    with pytest.raises(SystemExit) as stop:
        script.main(["trajectory", *given, *args])
    assert stop.value.code == 2
    assert NO_RUN_USAGE in capsys.readouterr().err


def test_trajectory_of_a_stretch_is_cut_by_from_and_to(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    lines = [
        *read_call(0, "c1", "/before.py"),
        *read_call(60, "c2", "/a.py"),
        *read_call(120, "c3", "/b.py"),
        *read_call(180, "c4", "/after.py"),
    ]
    add_session(tmp_path, "s9", list(lines))
    window = ["--from", "2026-12-01T10:01:00+00:00", "--to", "2026-12-01T10:02:00+00:00"]
    assert script.main(["trajectory", "--session", "s9", *window, *args]) == 0
    assert capsys.readouterr().out.splitlines() == CONDENSED


def test_trajectory_of_a_session_whose_transcript_is_gone_ends_with_status_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    window = ["--from", "2026-12-01T10:01:00+00:00", "--to", "2026-12-01T10:02:00+00:00"]
    assert script.main(["trajectory", "--session", "s9", *window, *args]) == 3
    captured = capsys.readouterr()
    assert "trajectory: the transcript of s9 is gone" in captured.out + captured.err


def test_trajectory_refuses_a_time_without_a_zone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_run(tmp_path)
    given = [
        "--session",
        "s9",
        "--from",
        "2026-12-01T10:00:00",
        "--to",
        "2026-12-01T11:00:00+00:00",
    ]
    with pytest.raises(SystemExit) as stop:
        script.main(["trajectory", *given, *args])
    assert stop.value.code == 2
    assert "not an ISO time with a zone" in capsys.readouterr().err


# --- sample --------------------------------------------------------------------


def billed(sec: int, msg_id: str, tokens: int, block: dict[str, object]) -> Line:
    line = asst(sec, block)
    message = line["message"]
    assert isinstance(message, dict)
    message["id"] = msg_id
    message["model"] = "big"
    message["usage"] = {"input_tokens": tokens, "output_tokens": 0}
    return line


def setup_sample(tmp_path: Path) -> list[str]:
    spec = {  # run id: (role, change, cost, minutes)
        "c1": ("code-reviewer", "ch1", "5", "2"),
        "c2": ("code-reviewer", "ch2", "1", "30"),
        "c3": ("code-reviewer", "ch3", "3", "3"),
        "c4": ("code-reviewer", "ch4", "4", "4"),
        "c5": ("code-reviewer", "ch4", "2", "11"),
        "u1": ("ux-reviewer", "ch1", "9", "50"),
        "u2": ("ux-reviewer", "ch2", "9", "50"),
        "u3": ("ux-reviewer", "ch3", "9", "50"),
    }
    runs, stamps = [], []
    for run_id, (role, change, cost, minutes) in spec.items():
        run = ledger_row(run_id, role, change)
        run["cost_usd"] = cost
        runs.append(run)
        stamp = dict.fromkeys(times.AGENT_TIMES_HEADER, "")
        stamp.update(run_id=run_id, agent=role, change=change, minutes=minutes, date="2026-12-02")
        stamps.append(stamp)
    csvfile.write_rows(tmp_path / "runs.csv", ledger.HEADER, runs)
    csvfile.write_rows(tmp_path / "agent-times.csv", times.AGENT_TIMES_HEADER, stamps)
    (tmp_path / "profile.md").write_text(PROFILE, encoding="utf-8")
    notice = "uv run python scripts/team/notify.py send --title 'G1: alpha' --text 'x'"
    session = [
        billed(0, "m1", 1_000_000, use("g1", "Bash", command=notice)),
        billed(60, "m2", 500_000, use("r1", "Read", file_path="/x")),
    ]
    add_session(tmp_path, "abcdef123456", list(session))
    assert project(tmp_path).is_dir()
    return options(tmp_path)


def test_sample_lists_each_subject_with_its_picks_and_the_lead_s_stretches(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 0
    shown = [line for line in capsys.readouterr().out.splitlines() if line]
    assert shown == [
        "### code-reviewer",
        "c1 costliest ch1 5.00 2",
        "c2 longest+overrun ch2 1.00 30",
        "c5 overrun ch4 2.00 11",
        "c3 median ch3 3.00 3",
        "### lead",
        "abcdef123456 2026-12-01T10:00:00+00:00 2026-12-01T10:00:00+00:00 alpha PROPOSE 4.00",
        "abcdef123456 2026-12-01T10:01:00+00:00 2026-12-01T10:01:00+00:00 alpha BUILD 2.00",
    ]


def add_runs(tmp_path: Path, extra: list[Row]) -> None:
    """Add ledger rows to those ``setup_sample`` wrote."""
    rows = ledger.read_ledger(tmp_path / "runs.csv")
    csvfile.write_rows(tmp_path / "runs.csv", ledger.HEADER, [*rows, *extra])


def test_sample_leaves_out_a_role_under_four_changes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Guard, passes today: it covers the loop over the roles in `sample_action` and the
    # reviewer's mutation `found = []`.
    args = setup_sample(tmp_path)
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 0
    out = capsys.readouterr().out
    assert "### code-reviewer" in out
    assert "ux-reviewer" not in out


def test_sample_after_every_run_says_so_and_still_lists_the_lead(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    assert script.main(["sample", "--since", "2030-01-01", *args]) == 0
    shown = [line for line in capsys.readouterr().out.splitlines() if line]
    assert shown == ["sample: no role ran in 4 or more changes since 2030-01-01", "### lead"]


def test_sample_with_no_subject_still_prints_the_lead_stretches(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    kept = [
        row for row in ledger.read_ledger(tmp_path / "runs.csv") if row["agent"] == "ux-reviewer"
    ]
    csvfile.write_rows(tmp_path / "runs.csv", ledger.HEADER, kept)
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 0
    shown = [line for line in capsys.readouterr().out.splitlines() if line]
    assert shown == [
        "sample: no role ran in 4 or more changes since 2026-12-01",
        "### lead",
        "abcdef123456 2026-12-01T10:00:00+00:00 2026-12-01T10:00:00+00:00 alpha PROPOSE 4.00",
        "abcdef123456 2026-12-01T10:01:00+00:00 2026-12-01T10:01:00+00:00 alpha BUILD 2.00",
    ]


def test_sample_lists_only_the_runs_since_the_date(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    old = ledger_row("old1", "code-reviewer", "ch0")
    old.update(date="2026-11-20", cost_usd="99")
    add_runs(tmp_path, [old])
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 0
    assert "old1" not in capsys.readouterr().out


def test_sample_does_not_count_adhoc_session_or_retro_names_as_changes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    add_runs(
        tmp_path,
        [ledger_row("x1", "ux-reviewer", "adhoc"), ledger_row("x2", "ux-reviewer", "retro-08")],
    )
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 0
    assert "ux-reviewer" not in capsys.readouterr().out


def test_sample_never_picks_a_run_of_a_retro_even_when_it_is_the_costliest(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    retro = ledger_row("rr1", "code-reviewer", "retro-08")
    retro.update(date="2026-12-02", cost_usd="99")
    add_runs(tmp_path, [retro])
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 0
    out = capsys.readouterr().out
    assert "c1 costliest ch1 5.00 2" in out
    assert "rr1" not in out


def test_sample_with_an_unreadable_record_ends_with_status_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_sample(tmp_path)
    (tmp_path / "runs.csv").unlink()
    (tmp_path / "runs.csv").mkdir()
    error = IsADirectoryError(21, "Is a directory", str(tmp_path / "runs.csv"))
    assert script.main(["sample", "--since", "2026-12-01", *args]) == 3
    captured = capsys.readouterr()
    assert f"cannot read the records for the sample: {error}" in captured.out + captured.err


def test_sample_needs_a_date(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    args = setup_sample(tmp_path)
    with pytest.raises(SystemExit) as stop:
        script.main(["sample", *args])
    assert stop.value.code == 2
    assert "error: sample needs --since DATE" in capsys.readouterr().err
