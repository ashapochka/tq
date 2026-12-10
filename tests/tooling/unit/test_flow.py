"""Tests of the workflow script (ADR-23, B-72): judges, step runner, report, tasks, main.

Every test gives a fake runner in place of ``subprocess.run``, so no subprocess starts
(coverage counts subprocesses). The one real ``uv run pytest`` run is in ``test_flow_red.py``.
"""

import os
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

import flow
from flow import (
    PY,
    first_commit_scope,
    fixes_steps,
    green_steps,
    main,
    newest_session,
    qa_end_steps,
    qa_start_steps,
    red_steps,
    report_steps,
    verify_steps,
)
from flow_qa import CHANGED_GATES, GATES, qa_pack
from flow_red import RED_ARGV, RED_ENV
from flow_steps import (
    Result,
    Step,
    Verdict,
    exit_zero,
    report,
    run_steps,
    same_as,
    save_to,
    show_all,
    triggers,
)
from team_lib.transcripts import project_dir

Reply = tuple[int, str]


class FakeRunner:
    """A stand-in for ``subprocess.run``: records each call and answers from ``reply``."""

    def __init__(self, reply: Callable[[tuple[str, ...]], Reply] | None = None) -> None:
        self.reply = reply or (lambda argv: (0, ""))
        self.calls: list[tuple[tuple[str, ...], dict[str, Any]]] = []

    def __call__(self, argv: Any, **kwargs: Any) -> "subprocess.CompletedProcess[str]":
        argv = tuple(argv)
        self.calls.append((argv, kwargs))
        code, output = self.reply(argv)
        return subprocess.CompletedProcess(argv, code, stdout=output)

    @property
    def argvs(self) -> list[tuple[str, ...]]:
        return [argv for argv, _ in self.calls]


def step(name: str, argv: tuple[str, ...] = ("x",), judge: Any = exit_zero) -> Step:
    return Step(name, argv, judge)


def status_of(argv: list[str], runner: Any) -> int:
    """The exit status of ``main``, whether it returns it or exits with it."""
    try:
        return main(argv, runner)
    except SystemExit as stop:
        return int(stop.code or 0)


# --- the judges ---------------------------------------------------------------------------


def test_exit_zero_is_ok_on_status_zero_and_summarizes_the_last_non_empty_line() -> None:
    assert exit_zero(0, "first\n  == 3 passed ==  \n\n") == Verdict(True, "3 passed", ())


def test_exit_zero_has_an_empty_summary_for_an_empty_output() -> None:
    assert exit_zero(0, "") == Verdict(True, "", ())


def test_exit_zero_shows_the_last_30_lines_on_failure() -> None:
    lines = [f"line {number}" for number in range(40)]
    verdict = exit_zero(1, "\n".join(lines) + "\n")
    assert not verdict.ok
    assert verdict.summary == "line 39"
    assert verdict.details == tuple(lines[-30:])


def test_show_all_shows_every_line_without_trailing_spaces() -> None:
    verdict = show_all(0, "one  \n\n two\n")
    assert verdict == Verdict(True, "two", ("one", "", " two"))


def test_show_all_fails_on_a_nonzero_status() -> None:
    verdict = show_all(2, "bad\n")
    assert not verdict.ok
    assert verdict.summary == "bad"
    assert verdict.details == ("bad",)


def test_save_to_writes_the_output_and_counts_the_lines(tmp_path: Path) -> None:
    path = tmp_path / "baseline.txt"
    verdict = save_to(path)(0, "a\nb\n")
    assert path.read_text(encoding="utf-8") == "a\nb\n"
    assert verdict == Verdict(True, f"saved 2 lines to {path}", ())


def test_save_to_creates_the_missing_folder_of_the_file(tmp_path: Path) -> None:
    path = tmp_path / "new" / "deeper" / "baseline.txt"
    assert save_to(path)(0, "a\n").ok
    assert path.read_text(encoding="utf-8") == "a\n"


def test_save_to_fails_like_exit_zero_on_a_nonzero_status(tmp_path: Path) -> None:
    verdict = save_to(tmp_path / "baseline.txt")(1, "boom\n")
    assert not verdict.ok
    assert verdict.summary == "boom"


def test_same_as_is_ok_when_the_output_equals_the_baseline(tmp_path: Path) -> None:
    path = tmp_path / "baseline.txt"
    path.write_text("a\nb\n", encoding="utf-8")
    assert same_as(path)(0, "a\nb\n") == Verdict(True, "unchanged since the baseline", ())


def test_same_as_shows_each_changed_line_in_sorted_order(tmp_path: Path) -> None:
    path = tmp_path / "baseline.txt"
    path.write_text("keep\nold b\nold a\n", encoding="utf-8")
    verdict = same_as(path)(0, "new b\nkeep\nnew a\n")
    assert not verdict.ok
    assert verdict.summary == "changed since the baseline"
    assert verdict.details == ("+ new a", "+ new b", "- old a", "- old b")


def test_same_as_names_the_missing_baseline(tmp_path: Path) -> None:
    path = tmp_path / "none.txt"
    verdict = same_as(path)(0, "a\n")
    assert not verdict.ok
    assert verdict.summary == f"no baseline: run qa-start first ({path})"


def test_triggers_says_so_when_there_is_none() -> None:
    assert triggers(0, "checked\nall quiet\n") == Verdict(True, "no TRIGGER", ())


def test_triggers_counts_and_shows_the_trigger_lines() -> None:
    output = "note\nTRIGGER: new module\nTRIGGER: new layer\n"
    verdict = triggers(0, output)
    assert verdict.ok
    assert verdict.summary == "2 TRIGGER lines"
    assert verdict.details == ("TRIGGER: new module", "TRIGGER: new layer")


def test_triggers_fails_like_exit_zero_on_a_nonzero_status() -> None:
    verdict = triggers(1, "oops\n")
    assert not verdict.ok
    assert verdict.summary == "oops"
    assert verdict.details == ("oops",)


# --- run_steps ----------------------------------------------------------------------------


def test_run_steps_runs_each_step_in_order_with_the_documented_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FLOW_TEST_KEPT", "kept")
    monkeypatch.setenv("FLOW_TEST_OVER", "old")
    runner = FakeRunner(lambda argv: (0, f"out of {argv[0]}\n"))
    steps = [
        Step("first", ("a", "1"), exit_zero, (("FLOW_TEST_OVER", "new"), ("ADDED", "yes"))),
        Step("second", ("b",), exit_zero),
    ]
    results = run_steps(steps, tmp_path, tmp_path, runner)
    assert runner.argvs == [("a", "1"), ("b",)]
    kwargs = runner.calls[0][1]
    assert kwargs["cwd"] == tmp_path
    assert kwargs["stdout"] == subprocess.PIPE
    assert kwargs["stderr"] == subprocess.STDOUT
    assert kwargs["text"] is True
    assert kwargs["encoding"] == "utf-8"
    assert kwargs["errors"] == "replace"
    assert kwargs["check"] is False
    assert kwargs["env"] == {**os.environ, "FLOW_TEST_OVER": "new", "ADDED": "yes"}
    assert runner.calls[1][1]["env"] == dict(os.environ)
    assert [result.step for result in results] == steps
    assert [result.status for result in results] == ["ok", "ok"]
    assert results[0].verdict == Verdict(True, "out of a", ())
    assert all(result.seconds >= 0 for result in results)


def test_run_steps_writes_one_numbered_log_per_step(tmp_path: Path) -> None:
    runner = FakeRunner(lambda argv: (0, f"output {argv[0]}\n"))
    steps = [step("fingerprint check test", ("a",)), step("qa scripted pass", ("b",))]
    run_steps(steps, tmp_path, tmp_path, runner)
    assert (tmp_path / "1-fingerprint-check-test.log").read_text(encoding="utf-8") == "output a\n"
    assert (tmp_path / "2-qa-scripted-pass.log").read_text(encoding="utf-8") == "output b\n"


def test_run_steps_passes_the_status_and_output_to_the_judge(tmp_path: Path) -> None:
    seen: list[tuple[int, str]] = []

    def judge(code: int, output: str) -> Verdict:
        seen.append((code, output))
        return Verdict(True, "judged")

    runner = FakeRunner(lambda argv: (3, "text\n"))
    results = run_steps([step("only", judge=judge)], tmp_path, tmp_path, runner)
    assert seen == [(3, "text\n")]
    assert results[0].verdict == Verdict(True, "judged")


def test_run_steps_stops_at_the_first_failure_and_skips_the_rest(tmp_path: Path) -> None:
    runner = FakeRunner(lambda argv: (1 if argv == ("b",) else 0, "x\n"))
    steps = [step("one", ("a",)), step("two", ("b",)), step("three", ("c",)), step("four", ("d",))]
    results = run_steps(steps, tmp_path, tmp_path, runner)
    assert [result.status for result in results] == ["ok", "FAIL", "skip", "skip"]
    assert runner.argvs == [("a",), ("b",)]
    assert results[2].verdict == Verdict(False, "")
    assert results[1].verdict.ok is False


def test_run_steps_goes_on_after_a_failed_step_with_stop_false(tmp_path: Path) -> None:
    runner = FakeRunner(lambda argv: (1 if argv == ("b",) else 0, "x\n"))
    steps = [
        step("one", ("a",)),
        Step("two", ("b",), exit_zero, stop=False),
        step("three", ("c",)),
    ]
    results = run_steps(steps, tmp_path, tmp_path, runner)
    assert [result.status for result in results] == ["ok", "FAIL", "ok"]
    assert runner.argvs == [("a",), ("b",), ("c",)]


def test_run_steps_fails_a_step_whose_verdict_is_not_ok_even_on_status_zero(tmp_path: Path) -> None:
    def judge(code: int, output: str) -> Verdict:
        return Verdict(False, "changed")

    runner = FakeRunner()
    results = run_steps([step("one", judge=judge), step("two")], tmp_path, tmp_path, runner)
    assert [result.status for result in results] == ["FAIL", "skip"]
    assert runner.argvs == [("x",)]


@pytest.mark.parametrize("error", [FileNotFoundError, PermissionError])
def test_run_steps_turns_an_oserror_into_status_127(tmp_path: Path, error: type[OSError]) -> None:
    seen: list[tuple[int, str]] = []

    def judge(code: int, output: str) -> Verdict:
        seen.append((code, output))
        return Verdict(False, "judged")

    def runner(argv: Any, **kwargs: Any) -> "subprocess.CompletedProcess[str]":
        raise error("no such file")

    results = run_steps([step("lost", ("nowhere", "x"), judge)], tmp_path, tmp_path, runner)
    assert seen[0][0] == 127
    assert seen[0][1].strip() == "cannot run nowhere: no such file"
    assert results[0].status == "FAIL"
    log = (tmp_path / "1-lost.log").read_text(encoding="utf-8")
    assert "cannot run nowhere: no such file" in log


# --- report -------------------------------------------------------------------------------


def test_report_prints_the_lines_the_design_gives(tmp_path: Path) -> None:
    results = [
        Result(step("short"), "ok", 1.5, Verdict(True, "fine", ("shown",))),
        Result(step("longer name"), "FAIL", 12.5, Verdict(False, "boom", ("d1", "d2"))),
        Result(step("last"), "skip", 0.0, Verdict(False, "")),
    ]
    width = len("longer name") + 2
    expected = [
        "ok".ljust(5) + " " + "short".ljust(width) + f"{1.5:6.1f}s" + "  fine",
        "      shown",
        "FAIL".ljust(5) + " " + "longer name".ljust(width) + f"{12.5:6.1f}s" + "  boom",
        "      d1",
        "      d2",
        "skip  last",
        f"1 of 3 steps passed. Logs: {tmp_path}",
    ]
    assert report(results, tmp_path) == "\n".join(expected)


# --- the task builders --------------------------------------------------------------------


def shape(steps: tuple[Step, ...]) -> list[tuple[str, tuple[str, ...]]]:
    return [(each.name, each.argv) for each in steps]


def test_py_is_uv_run_python() -> None:
    assert PY == ("uv", "run", "python")


def test_red_steps_check_the_test_lane_run_red_and_save_the_code_lane() -> None:
    steps = red_steps("fp/test", "fp/code", ("a::t",), ("p::t",))
    assert shape(steps) == [
        (
            "fingerprint check test",
            (*PY, "scripts/lane_fingerprint.py", "check", "test", "fp/test"),
        ),
        ("red run", (*RED_ARGV, "a::t", "p::t")),
        ("fingerprint save code", (*PY, "scripts/lane_fingerprint.py", "save", "code", "fp/code")),
    ]
    assert steps[0].judge is exit_zero
    assert steps[1].env == RED_ENV
    assert steps[2].judge is exit_zero
    verdict = steps[1].judge(1, "FAILED a::t - boom\nPASSED p::t\n")
    assert verdict.ok


def test_green_steps_check_the_code_lane_then_run_the_gates() -> None:
    steps = green_steps("fp/code", None)
    assert shape(steps) == [
        (
            "fingerprint check code",
            (*PY, "scripts/lane_fingerprint.py", "check", "code", "fp/code"),
        ),
        ("gates", (*PY, "scripts/run_gates.py", "--changed")),
    ]
    assert steps[1].argv == CHANGED_GATES
    assert [each.judge for each in steps] == [exit_zero, exit_zero]


def test_the_changed_gate_command_is_the_plain_one_with_changed() -> None:
    assert (*GATES, "--changed") == CHANGED_GATES


def test_green_steps_with_save_test_save_the_test_lane_last() -> None:
    steps = green_steps("fp/code", "fp/test")
    assert shape(steps)[2:] == [
        ("fingerprint save test", (*PY, "scripts/lane_fingerprint.py", "save", "test", "fp/test")),
    ]
    assert steps[2].judge is exit_zero


def test_verify_steps_run_the_full_gates_first_and_stop_when_they_fail() -> None:
    steps = verify_steps("main", "out")
    assert shape(steps)[0] == ("gates", (*PY, "scripts/run_gates.py"))
    assert steps[0].argv == GATES
    assert "--changed" not in steps[0].argv
    assert steps[0].judge is exit_zero
    assert steps[0].stop is True
    assert [each.name for each in steps][1] == "review diff"


def test_verify_steps_diff_the_review_and_list_the_triggers() -> None:
    steps = verify_steps("main", "out")[1:]
    assert shape(steps) == [
        (
            "review diff",
            (*PY, "scripts/review_diff.py", "full", "main", "out/review.diff", "out/review.snap"),
        ),
        ("architecture candidates", (*PY, "scripts/architecture_candidates.py")),
    ]
    assert steps[0].judge is exit_zero
    assert steps[1].judge is triggers


def test_fixes_steps_run_the_gates_the_qa_pass_and_the_diff_since() -> None:
    steps = fixes_steps("snap", "out.diff")
    assert steps[0].argv == GATES
    assert shape(steps) == [
        ("gates", (*PY, "scripts/run_gates.py")),
        ("qa scripted pass", (*PY, "scripts/qa_run.py", "--pack", "HEAD")),
        ("qa defect check", (*PY, "scripts/qa_run.py", "--check-defects")),
        ("review diff since", (*PY, "scripts/review_diff.py", "since", "snap", "out.diff")),
    ]
    assert [each.judge for each in steps] == [exit_zero, exit_zero, show_all, exit_zero]
    assert [each.stop for each in steps] == [True, False, True, True]


def test_qa_start_steps_save_the_baseline_then_run_the_scope(tmp_path: Path) -> None:
    steps = qa_start_steps(str(tmp_path), ("--since", "HEAD"), "my trigger")
    assert shape(steps) == [
        ("qa baseline", ("git", "status", "--short", "--", ".", ":!qa")),
        ("qa run log heading", (*PY, "scripts/qa_run.py", "--log-heading", "my trigger")),
        ("qa scripted pass", (*PY, "scripts/qa_run.py", "--since", "HEAD")),
    ]
    assert steps[1].judge is exit_zero
    assert steps[2].judge is show_all
    verdict = steps[0].judge(0, " M a.py\n")
    assert (tmp_path / "qa-baseline.txt").read_text(encoding="utf-8") == " M a.py\n"
    assert verdict.ok


def test_qa_end_steps_compare_with_the_baseline_then_check_the_qa(tmp_path: Path) -> None:
    steps = qa_end_steps(str(tmp_path))
    assert shape(steps) == [
        ("qa baseline check", ("git", "status", "--short", "--", ".", ":!qa")),
        ("qa scripted pass", (*PY, "scripts/qa_run.py", "--pack", "HEAD")),
        ("qa run log check", (*PY, "scripts/qa_run.py", "--check-log")),
        ("qa defect check", (*PY, "scripts/qa_run.py", "--check-defects")),
    ]
    assert steps[1].judge is exit_zero
    assert steps[2].judge is exit_zero
    assert steps[3].judge is show_all
    assert [each.stop for each in steps] == [True, False, False, True]
    assert not steps[0].judge(0, "").ok
    (tmp_path / "qa-baseline.txt").write_text(" M a.py\n", encoding="utf-8")
    assert steps[0].judge(0, " M a.py\n").summary == "unchanged since the baseline"
    assert steps[0].judge(0, " M b.py\n").summary == "changed since the baseline"


def test_qa_end_and_fixes_steps_give_the_base_to_the_pack() -> None:
    assert (*PY, "scripts/qa_run.py", "--pack", "v1") in [
        each.argv for each in qa_end_steps("folder", "v1")
    ]
    assert (*PY, "scripts/qa_run.py", "--pack", "v1") in [
        each.argv for each in fixes_steps("snap", "out", "v1")
    ]


def test_main_qa_end_and_fixes_run_the_pack_since_the_given_revision(tmp_path: Path) -> None:
    (tmp_path / "qa-baseline.txt").write_text("", encoding="utf-8")
    runner = FakeRunner()
    end = ["--logs", str(tmp_path / "a"), "qa-end", str(tmp_path), "--since", "base1"]
    assert main(end, runner) == 0
    fixes = ["--logs", str(tmp_path / "b"), "fixes", "snap", "out", "--since", "base2"]
    assert main(fixes, runner) == 0
    assert (*PY, "scripts/qa_run.py", "--pack", "base1") in runner.argvs
    assert (*PY, "scripts/qa_run.py", "--pack", "base2") in runner.argvs
    assert (*PY, "scripts/qa_run.py", "--all") not in runner.argvs


def test_main_qa_end_and_fixes_default_the_pack_to_head(tmp_path: Path) -> None:
    (tmp_path / "qa-baseline.txt").write_text("", encoding="utf-8")
    runner = FakeRunner()
    assert main(["--logs", str(tmp_path / "a"), "qa-end", str(tmp_path)], runner) == 0
    assert main(["--logs", str(tmp_path / "b"), "fixes", "snap", "out"], runner) == 0
    assert runner.argvs.count((*PY, "scripts/qa_run.py", "--pack", "HEAD")) == 2


def test_report_steps_harvest_then_show_the_costs_and_the_watched_paths() -> None:
    steps = report_steps("chg", "base", "sess", ("a.py", "b/"))
    costs = (*PY, "scripts/team/agent_costs.py")
    assert shape(steps) == [
        ("harvest", (*costs, "harvest")),
        ("change cost", (*costs, "report", "--change", "chg")),
        ("Lead session cost", (*costs, "report", "--run", "sess")),
        ("change KPIs", (*costs, "kpis", "--change", "chg", "--run", "sess")),
        ("work records", (*costs, "work", "--change", "chg")),
        ("watched paths changed", ("git", "diff", "--stat", "base", "--", "a.py", "b/")),
        (
            "watched paths new",
            ("git", "ls-files", "--others", "--exclude-standard", "--", "a.py", "b/"),
        ),
    ]
    assert [each.judge for each in steps] == [exit_zero] + [show_all] * 6


def test_report_steps_pass_the_g1_time_to_the_kpis_step() -> None:
    steps = report_steps("chg", "base", "sess", ("a.py",), "2026-12-03T10:16Z")
    costs = (*PY, "scripts/team/agent_costs.py")
    kpis = next(each for each in steps if each.name == "change KPIs")
    assert kpis.argv == (
        *costs,
        "kpis",
        "--change",
        "chg",
        "--run",
        "sess",
        "--g1",
        "2026-12-03T10:16Z",
    )
    assert kpis.judge == show_all
    assert [each.name for each in steps].index("change KPIs") == 3


# --- first_commit_scope, watched_paths, newest_session --------------------------------------


def test_first_commit_scope_starts_before_the_first_commit_of_the_change() -> None:
    runner = FakeRunner(lambda argv: (0, "abc1234\ndef5678\n"))
    assert first_commit_scope("my-change", runner) == ("--since", "abc1234~1")
    assert runner.argvs == [
        (
            "git",
            "log",
            "--reverse",
            "--format=%h",
            "--",
            "openspec/changes/my-change",
            "openspec/changes/archive/*-my-change",
        )
    ]


def test_first_commit_scope_falls_back_to_head_when_there_is_no_commit() -> None:
    assert first_commit_scope("new", FakeRunner()) == ("--since", "HEAD")


def test_newest_session_is_the_stem_of_the_newest_jsonl(tmp_path: Path) -> None:
    for name, when in (("old.jsonl", 1_000_000), ("new.jsonl", 3_000_000), ("note.txt", 5_000_000)):
        path = tmp_path / name
        path.write_text("{}", encoding="utf-8")
        os.utime(path, (when, when))
    assert newest_session(tmp_path) == "new"


def test_newest_session_is_none_for_a_folder_with_no_transcript(tmp_path: Path) -> None:
    (tmp_path / "note.txt").write_text("x", encoding="utf-8")
    assert newest_session(tmp_path) is None


# --- main ---------------------------------------------------------------------------------


def test_the_docstring_says_the_script_is_a_check_script_of_the_devops_lane() -> None:
    # Changed (design D4): "A guard script: only the Lead edits it." is gone.
    assert flow.__doc__ is not None
    assert "A check script: in the devops engineer's lane, watched at G2." in flow.__doc__
    assert "only the Lead edits it" not in flow.__doc__


def test_red_steps_with_the_ops_lane_save_the_ops_lane() -> None:
    steps = red_steps("fp/test", "fp/ops", ("a::t",), (), "ops")
    assert shape(steps)[2] == (
        "fingerprint save ops",
        (*PY, "scripts/lane_fingerprint.py", "save", "ops", "fp/ops"),
    )
    assert shape(steps)[0][0] == "fingerprint check test"


def test_green_steps_with_the_ops_lane_check_the_ops_lane() -> None:
    steps = green_steps("fp/ops", "fp/test", "ops")
    assert shape(steps) == [
        (
            "fingerprint check ops",
            (*PY, "scripts/lane_fingerprint.py", "check", "ops", "fp/ops"),
        ),
        ("gates", (*PY, "scripts/run_gates.py", "--changed")),
        ("fingerprint save test", (*PY, "scripts/lane_fingerprint.py", "save", "test", "fp/test")),
    ]


def test_main_red_and_green_take_the_lane_and_default_to_code(tmp_path: Path) -> None:
    def reply(argv: tuple[str, ...]) -> Reply:
        if argv[: len(RED_ARGV)] == RED_ARGV:
            return 1, "FAILED a::t - boom\n"
        return 0, ""

    runner = FakeRunner(reply)
    red = ["--logs", str(tmp_path / "r"), "red", "tests", "fp", "--lane", "ops", "a::t"]
    assert main(red, runner) == 0
    assert (*PY, "scripts/lane_fingerprint.py", "save", "ops", "fp") in runner.argvs
    assert main(["--logs", str(tmp_path / "g"), "green", "fp", "--lane", "ops"], runner) == 0
    assert (*PY, "scripts/lane_fingerprint.py", "check", "ops", "fp") in runner.argvs
    plain = FakeRunner()
    assert main(["--logs", str(tmp_path / "d"), "green", "fp"], plain) == 0
    assert plain.argvs[0] == (*PY, "scripts/lane_fingerprint.py", "check", "code", "fp")


@pytest.mark.parametrize("task", [["green", "fp"], ["red", "tests", "fp", "a::t"]])
def test_main_exits_two_on_an_unknown_lane(task: list[str]) -> None:
    runner = FakeRunner()
    assert status_of([*task, "--lane", "other"], runner) == 2
    assert runner.calls == []


def test_the_moved_names_stay_importable_from_flow() -> None:
    # Boundary guard: passes on today's code; the names move to flow_qa (design D4).
    assert flow.fixes_steps is fixes_steps
    assert flow.qa_start_steps is qa_start_steps
    assert flow.qa_end_steps is qa_end_steps
    assert flow.DEFECT_CHECK.argv == (*PY, "scripts/qa_run.py", "--check-defects")


def test_flow_qa_holds_the_qa_pack_step() -> None:
    pack = qa_pack("v1")
    assert (pack.name, pack.argv) == (
        "qa scripted pass",
        (*PY, "scripts/qa_run.py", "--pack", "v1"),
    )
    assert pack.judge is exit_zero
    assert pack.stop is False


def test_main_runs_the_green_task_and_exits_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = FakeRunner(lambda argv: (0, "all fine\n"))
    logs = tmp_path / "logs"
    assert main(["--logs", str(logs), "green", "src"], runner) == 0
    assert runner.argvs == [
        (*PY, "scripts/lane_fingerprint.py", "check", "code", "src"),
        (*PY, "scripts/run_gates.py", "--changed"),
    ]
    assert f"2 of 2 steps passed. Logs: {logs}" in capsys.readouterr().out
    assert (logs / "1-fingerprint-check-code.log").read_text(encoding="utf-8") == "all fine\n"


def test_main_green_with_save_test_adds_the_third_step(tmp_path: Path) -> None:
    runner = FakeRunner()
    args = ["--logs", str(tmp_path), "green", "src", "--save-test", "tests"]
    assert main(args, runner) == 0
    assert runner.argvs[2] == (*PY, "scripts/lane_fingerprint.py", "save", "test", "tests")


def test_main_exits_one_and_skips_the_rest_when_a_step_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = FakeRunner(lambda argv: (1, "broken\n"))
    assert main(["--logs", str(tmp_path), "green", "src"], runner) == 1
    out = capsys.readouterr().out
    assert "FAIL  fingerprint check code" in out
    assert "skip  gates" in out
    assert "0 of 2 steps passed." in out


def test_main_uses_a_new_flow_folder_when_no_logs_are_given(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    assert main(["green", "src"], FakeRunner()) == 0
    made = [path for path in tmp_path.iterdir() if path.name.startswith("flow-")]
    assert len(made) == 1
    assert (made[0] / "2-gates.log").exists()


def test_main_runs_the_red_task_with_the_red_ids_and_the_added_environment(tmp_path: Path) -> None:
    def reply(argv: tuple[str, ...]) -> Reply:
        if argv[: len(RED_ARGV)] == RED_ARGV:
            return 1, "FAILED a::t - boom\nPASSED p::t\n"
        return 0, ""

    runner = FakeRunner(reply)
    args = ["--logs", str(tmp_path), "red", "tests", "src", "--passing", "p::t", "a::t"]
    assert main(args, runner) == 0
    assert runner.argvs == [
        (*PY, "scripts/lane_fingerprint.py", "check", "test", "tests"),
        (*RED_ARGV, "a::t", "p::t"),
        (*PY, "scripts/lane_fingerprint.py", "save", "code", "src"),
    ]
    assert runner.calls[1][1]["env"]["COLUMNS"] == "250"


def test_main_red_reads_ids_after_an_option_in_the_order_given(tmp_path: Path) -> None:
    # Guard for the refactor: passes on 3.13; 3.11 rejected ids after an option.
    def reply(argv: tuple[str, ...]) -> Reply:
        if argv[: len(RED_ARGV)] == RED_ARGV:
            return 1, "FAILED c::t\nFAILED a::t\nFAILED b::t\nPASSED p::t\n"
        return 0, ""

    runner = FakeRunner(reply)
    args = ["--logs", str(tmp_path), "red", "tests", "src", "c::t"]
    args += ["--lane", "ops", "a::t", "--passing", "p::t", "b::t"]
    assert main(args, runner) == 0
    assert runner.argvs[1] == (*RED_ARGV, "c::t", "a::t", "b::t", "p::t")


@pytest.mark.parametrize(
    ("task", "leftover"),
    [
        pytest.param(["red", "tfp", "mfp", "a::t", "--bogus"], "--bogus", id="red-unknown-option"),
        pytest.param(["green", "fp", "extra"], "extra", id="green-extra-argument"),
    ],
)
def test_main_exits_two_on_an_unrecognized_argument(
    task: list[str], leftover: str, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = FakeRunner()
    assert status_of(task, runner) == 2
    assert runner.calls == []
    assert f"unrecognized arguments: {leftover}" in capsys.readouterr().err


def test_main_exits_one_when_a_red_test_passes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = FakeRunner(lambda argv: (0, "PASSED a::t\n"))
    assert main(["--logs", str(tmp_path), "red", "tests", "src", "a::t"], runner) == 1
    assert "skip  fingerprint save code" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("extra", "scope"),
    [
        ([], ("--since", "HEAD")),
        (["--all"], ("--all",)),
        (["--since", "v1"], ("--since", "v1")),
        (["--change", "chg"], ("--since", "abc~1")),
    ],
)
def test_main_qa_start_gives_the_scope_to_the_qa_runner(
    tmp_path: Path, extra: list[str], scope: tuple[str, ...]
) -> None:
    def reply(argv: tuple[str, ...]) -> Reply:
        return (0, "abc\ndef\n") if argv[:2] == ("git", "log") else (0, "")

    runner = FakeRunner(reply)
    assert main(["--logs", str(tmp_path), "qa-start", str(tmp_path), *extra], runner) == 0
    assert (*PY, "scripts/qa_run.py", *scope) in runner.argvs
    assert (tmp_path / "qa-baseline.txt").exists()


@pytest.mark.parametrize(
    ("extra", "trigger"),
    [
        ([], "adhoc"),
        (["--change", "chg"], "chg"),
        (["--trigger", "my text"], "my text"),
        (["--change", "chg", "--trigger", "my text"], "my text"),
        (["--trigger", ""], ""),
        (["--change", "chg", "--trigger", ""], ""),
    ],
)
def test_main_qa_start_gives_the_trigger_to_the_run_log_heading(
    tmp_path: Path, extra: list[str], trigger: str
) -> None:
    def reply(argv: tuple[str, ...]) -> Reply:
        return (0, "abc\ndef\n") if argv[:2] == ("git", "log") else (0, "")

    runner = FakeRunner(reply)
    assert main(["--logs", str(tmp_path), "qa-start", str(tmp_path), *extra], runner) == 0
    assert (*PY, "scripts/qa_run.py", "--log-heading", trigger) in runner.argvs


def test_main_qa_start_creates_the_missing_folder_of_the_baseline(tmp_path: Path) -> None:
    folder = tmp_path / "new"
    assert main(["--logs", str(tmp_path / "logs"), "qa-start", str(folder)], FakeRunner()) == 0
    assert (folder / "qa-baseline.txt").exists()


def test_main_verify_creates_the_output_folder_before_the_steps_run(tmp_path: Path) -> None:
    out = tmp_path / "out"
    existed: list[bool] = []

    def reply(argv: tuple[str, ...]) -> Reply:
        existed.append(out.is_dir())
        return 0, ""

    args = ["--logs", str(tmp_path / "logs"), "verify", "HEAD", str(out)]
    assert main(args, FakeRunner(reply)) == 0
    assert existed
    assert all(existed)


def test_main_qa_end_exits_one_without_a_baseline(tmp_path: Path) -> None:
    assert main(["--logs", str(tmp_path), "qa-end", str(tmp_path)], FakeRunner()) == 1


def test_main_qa_end_exits_zero_when_the_state_matches_the_baseline(tmp_path: Path) -> None:
    (tmp_path / "qa-baseline.txt").write_text("", encoding="utf-8")
    assert main(["--logs", str(tmp_path), "qa-end", str(tmp_path)], FakeRunner()) == 0


def test_main_verify_and_fixes_run_their_steps(tmp_path: Path) -> None:
    runner = FakeRunner()
    assert main(["--logs", str(tmp_path), "verify", "main", "out"], runner) == 0
    assert main(["--logs", str(tmp_path), "fixes", "snap", "out"], runner) == 0
    assert (*PY, "scripts/review_diff.py", "since", "snap", "out") in runner.argvs
    assert (*PY, "scripts/architecture_candidates.py") in runner.argvs


SAMPLE_MAP = "- `a.py` (key: watched at G2): a.\n"


def report_in(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    map_text: str,
    *extra: str,
    session: str | None = "abc",
) -> tuple[int, FakeRunner]:
    """Run ``flow report`` in a tmp repository whose STRUCTURE.md holds ``map_text``.

    It gives ``--session abc`` unless ``session`` is another id, or ``None`` for none.
    """
    monkeypatch.chdir(tmp_path)
    (tmp_path / "STRUCTURE.md").write_text(map_text, encoding="utf-8")
    runner = FakeRunner()
    given = ["--session", session] if session else []
    args = ["--logs", str(tmp_path / "logs"), "report", "chg", "base", *given, *extra]
    return status_of(args, runner), runner


def test_main_report_with_a_session_runs_the_cost_and_watched_steps(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = "- `a.py` (key: watched at G2): a.\n- `b/` (keys: x, watched at G2): b.\n"
    status, runner = report_in(tmp_path, monkeypatch, text)
    assert status == 0
    costs = (*PY, "scripts/team/agent_costs.py")
    assert (*costs, "report", "--run", "abc") in runner.argvs
    assert (*costs, "work", "--change", "chg") in runner.argvs
    assert ("git", "diff", "--stat", "base", "--", "a.py", "b/") in runner.argvs


def test_main_report_exits_two_when_the_map_lacks_the_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    status, _ = report_in(tmp_path, monkeypatch, "- `a.py` (key: other): a.\n")
    assert status == 2
    assert (
        'flow report: STRUCTURE.md lists no path under the key "watched at G2"'
        in capsys.readouterr().err
    )


def test_main_report_exits_two_when_structure_md_cannot_be_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    args = ["--logs", str(tmp_path / "logs"), "report", "chg", "base", "--session", "abc"]
    assert status_of(args, FakeRunner()) == 2
    expected = "flow report: cannot read STRUCTURE.md: No such file or directory"
    assert expected in capsys.readouterr().err


def test_main_report_exits_two_when_the_map_has_no_key_tags(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    status, _ = report_in(tmp_path, monkeypatch, "Only prose.\n")
    assert status == 2
    assert 'lists no path under the key "watched at G2"' in capsys.readouterr().err


def test_main_report_exits_two_on_a_tag_that_does_not_parse(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    line = "- `a.py` (keys: a, b: text"
    status, _ = report_in(tmp_path, monkeypatch, f"{line}\n")
    assert status == 2
    expected = f"flow report: STRUCTURE.md: line 1: a key tag that does not parse: {line}"
    assert expected in capsys.readouterr().err


def test_main_report_passes_g1_to_the_kpis_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    status, runner = report_in(tmp_path, monkeypatch, SAMPLE_MAP, "--g1", "2026-12-03T10:16Z")
    assert status == 0
    costs = (*PY, "scripts/team/agent_costs.py")
    kpis = (*costs, "kpis", "--change", "chg", "--run", "abc")
    assert (*kpis, "--g1", "2026-12-03T10:16Z") in runner.argvs
    assert kpis not in runner.argvs


def test_main_report_without_g1_gives_the_kpis_step_no_g1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    status, runner = report_in(tmp_path, monkeypatch, SAMPLE_MAP)
    assert status == 0
    costs = (*PY, "scripts/team/agent_costs.py")
    assert (*costs, "kpis", "--change", "chg", "--run", "abc") in runner.argvs


def test_main_report_uses_the_newest_transcript_of_the_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    folder = project_dir(Path.cwd(), Path.home())
    folder.mkdir(parents=True)
    (folder / "lead-session.jsonl").write_text("{}", encoding="utf-8")
    status, runner = report_in(tmp_path, monkeypatch, SAMPLE_MAP, session=None)
    assert status == 0
    assert (*PY, "scripts/team/agent_costs.py", "report", "--run", "lead-session") in runner.argvs


def test_main_report_without_a_session_transcript_is_a_usage_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    folder = project_dir(Path.cwd(), Path.home())
    folder.mkdir(parents=True)
    status, _ = report_in(tmp_path, monkeypatch, SAMPLE_MAP, session=None)
    assert status == 2
    err = capsys.readouterr().err
    assert f"flow: no session transcript in {folder}; give --session ID" in err


@pytest.mark.parametrize("argv", [["bogus"], ["red", "only-one"], ["green"], []])
def test_main_exits_two_on_a_usage_error(argv: list[str]) -> None:
    assert status_of(argv, FakeRunner()) == 2


def test_red_reads_its_ids_and_passing_ids_from_an_at_file(tmp_path: Path) -> None:
    listing = tmp_path / "ids.txt"
    listing.write_text("tests/a.py::t[= -1-w]\n--passing=tests/b.py::u[a b]\n", encoding="utf-8")

    def reply(argv: tuple[str, ...]) -> Reply:
        if argv[: len(RED_ARGV)] == RED_ARGV:
            return 1, "FAILED tests/a.py::t[= -1-w] - x\nPASSED tests/b.py::u[a b]\n"
        return 0, ""

    runner = FakeRunner(reply)
    assert main(["--logs", str(tmp_path), "red", "tfp", "mfp", f"@{listing}"], runner) == 0
    assert runner.argvs[1] == (*RED_ARGV, "tests/a.py::t[= -1-w]", "tests/b.py::u[a b]")


@pytest.mark.parametrize(
    "tail",
    [["a::t", "--passing", "p::t "], ["a::t ", "--passing", "p::t"], ["a::t", "--passing= p"]],
)
def test_main_refuses_an_id_with_spaces_at_its_ends(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], tail: list[str]
) -> None:
    runner = FakeRunner()
    assert main(["--logs", str(tmp_path), "red", "tests", "src", *tail], runner) == 2
    err = capsys.readouterr().err
    assert "flow: an empty id, or one with spaces at its ends: '" in err
    assert runner.calls == []


def test_main_refuses_a_blank_line_of_an_at_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    listing = tmp_path / "ids.txt"
    listing.write_text("a::t\n\n", encoding="utf-8")
    runner = FakeRunner()
    assert main(["--logs", str(tmp_path), "red", "tests", "src", f"@{listing}"], runner) == 2
    assert "flow: an empty id, or one with spaces at its ends: ''" in capsys.readouterr().err
    assert runner.calls == []


def test_main_accepts_an_id_with_spaces_inside(tmp_path: Path) -> None:
    def reply(argv: tuple[str, ...]) -> Reply:
        if argv[: len(RED_ARGV)] == RED_ARGV:
            return 1, "FAILED tests/a.py::t[a b] - x\n"
        return 0, ""

    runner = FakeRunner(reply)
    args = ["--logs", str(tmp_path), "red", "tests", "src", "tests/a.py::t[a b]"]
    assert main(args, runner) == 0


def passing_only_reply(argv: tuple[str, ...]) -> Reply:
    if argv[: len(RED_ARGV)] == RED_ARGV:
        return 0, "==== short test summary info ====\nPASSED p::t\n"
    return 0, ""


def test_main_accepts_a_run_with_only_passing_ids(tmp_path: Path) -> None:
    runner = FakeRunner(passing_only_reply)
    args = ["--logs", str(tmp_path), "red", "tests", "src", "--passing", "p::t"]
    assert main(args, runner) == 0
    assert (*RED_ARGV, "p::t") in runner.argvs


def test_main_accepts_an_at_file_with_only_passing_lines(tmp_path: Path) -> None:
    listing = tmp_path / "ids.txt"
    listing.write_text("--passing=p::t\n", encoding="utf-8")
    runner = FakeRunner(passing_only_reply)
    assert main(["--logs", str(tmp_path), "red", "tests", "src", f"@{listing}"], runner) == 0
    assert (*RED_ARGV, "p::t") in runner.argvs


def test_main_refuses_a_red_run_with_neither_id_nor_passing_id(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = FakeRunner()
    assert main(["--logs", str(tmp_path), "red", "tests", "src"], runner) == 2
    assert "flow: red needs at least one id or --passing id" in capsys.readouterr().err
    assert runner.calls == []


def test_another_task_keeps_an_at_sign_as_a_plain_argument() -> None:
    args = flow._parser().parse_args(["verify", "@", "out"])
    assert args.base == "@"
