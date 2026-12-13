"""Tests of the gate command (ADR-19): all gates in one run, one summary line each.

``uv sync`` runs first and alone; the other gates run at the same time, each in its own
subprocess. The tests give fake gates (small ``python -c`` commands) to ``run_all`` and
``report``; ``main`` is tested with ``GATES`` replaced, and the real gates are never run.
"""

import locale
import re
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

import pytest

import run_gates
from run_gates import GATES, Gate, Result, main, report, run_all, run_gate, summary
from team_support.git_repo import git

WAIT = (
    "import os, sys, time\n"
    "def wait_for(path):\n"
    "    for _ in range(200):\n"
    "        if os.path.exists(path):\n"
    "            return True\n"
    "        time.sleep(0.05)\n"
    "    return False\n"
)


def py(name: str, code: str) -> Gate:
    """A fake gate that runs a few lines of Python."""
    return Gate(name, (sys.executable, "-c", code))


def ok(name: str, text: str = "fine") -> Gate:
    return py(name, f"print({text!r})")


def fail(name: str, text: str = "broken") -> Gate:
    return py(name, f"print({text!r}); raise SystemExit(1)")


def result(name: str, status: str, seconds: float, output: str) -> Result:
    return Result(Gate(name, ("x",)), status, seconds, output)


def log_files(logs: Path) -> list[Path]:
    """The log files of a run, in the order of the gates they belong to."""
    found = sorted(logs.iterdir(), key=lambda path: int(path.name.split("-", 1)[0]))
    assert all(re.fullmatch(r"\d+-[\w.+-]+\.log", path.name) for path in found), found
    return found


# --- the real gates -------------------------------------------------------------


def test_the_gate_names_are_the_short_names_of_the_report() -> None:
    assert [gate.name for gate in GATES] == [
        "uv sync",
        "ruff check",
        "ruff format --check",
        "mypy",
        "secret scan",
        "pytest --cov",
        "traceability",
        "openspec validate",
    ]


def test_the_secret_scan_gate_runs_the_script_after_mypy_and_before_pytest() -> None:
    names = [gate.name for gate in GATES]
    assert (
        names.index("mypy") + 1 == names.index("secret scan") == names.index(run_gates.PYTEST) - 1
    )
    (gate,) = [gate for gate in GATES if gate.name == "secret scan"]
    assert gate == Gate("secret scan", ("uv", "run", "python", "scripts/secret_scan.py"))


def test_the_pytest_gate_runs_on_parallel_workers() -> None:
    (gate,) = [gate for gate in GATES if gate.name == run_gates.PYTEST]
    assert "--numprocesses=auto" in gate.argv


# --- one gate ---------------------------------------------------------------------


def test_a_passing_gate_is_ok_and_its_output_is_logged(tmp_path: Path) -> None:
    log = tmp_path / "g.log"
    found = run_gate(ok("g", "hello"), tmp_path, log)
    assert (found.status, found.output) == ("ok", "hello\n")
    assert found.gate.name == "g"
    assert log.read_text(encoding="utf-8") == "hello\n"


def test_a_failing_gate_is_fail(tmp_path: Path) -> None:
    found = run_gate(fail("g", "boom"), tmp_path, tmp_path / "g.log")
    assert (found.status, found.output) == ("FAIL", "boom\n")


def test_stdout_and_stderr_go_to_one_output(tmp_path: Path) -> None:
    code = "import sys; print('out', flush=True); print('err', file=sys.stderr)"
    found = run_gate(py("g", code), tmp_path, tmp_path / "g.log")
    assert found.output.splitlines() == ["out", "err"]


def test_a_gate_runs_in_the_given_directory_with_the_callers_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GATE_PROBE", "from-the-caller")
    code = "import os; print(os.getcwd()); print(os.environ['GATE_PROBE'])"
    found = run_gate(py("g", code), tmp_path, tmp_path / "g.log")
    assert found.output.splitlines() == [str(tmp_path.resolve()), "from-the-caller"]


def test_the_time_of_a_gate_is_measured(tmp_path: Path) -> None:
    slow = run_gate(py("g", "import time; time.sleep(0.1)"), tmp_path, tmp_path / "g.log")
    assert 0.08 <= slow.seconds < 5


def test_a_gate_that_cannot_start_fails_with_a_message_and_a_log(tmp_path: Path) -> None:
    # F-04: an OSError is a FAIL, not a traceback.
    log = tmp_path / "g.log"
    found = run_gate(Gate("g", ("no-such-program-xyz", "--flag")), tmp_path, log)
    assert found.status == "FAIL"
    assert found.output.startswith("cannot run no-such-program-xyz: ")
    assert found.output.endswith("\n")
    assert log.read_text(encoding="utf-8") == found.output


def test_the_output_of_a_gate_is_decoded_with_replacement(tmp_path: Path) -> None:
    code = "import sys; sys.stdout.buffer.write(b'ok\\xff\\n')"
    found = run_gate(py("g", code), tmp_path, tmp_path / "g.log")
    assert found.status == "ok"
    assert found.output == "ok�\n"


def test_the_output_of_a_gate_is_read_as_utf8_whatever_the_locale(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(locale, "getpreferredencoding", lambda do_setlocale=True: "ascii")
    monkeypatch.setattr(locale, "getencoding", lambda: "ascii")
    log = tmp_path / "g.log"
    code = "import sys; sys.stdout.buffer.write('✓ é\\n'.encode('utf-8'))"
    found = run_gate(py("g", code), tmp_path, log)
    assert (found.status, found.output) == ("ok", "✓ é\n")
    assert log.read_text(encoding="utf-8") == "✓ é\n"


# --- all gates --------------------------------------------------------------------


def test_a_gate_that_cannot_start_does_not_stop_the_others_from_reporting(tmp_path: Path) -> None:
    gates = [ok("sync"), Gate("broken", ("no-such-program-xyz",)), ok("after", "fine")]
    logs = tmp_path / "logs"
    logs.mkdir()
    results = run_all(gates, tmp_path, logs)
    assert [r.status for r in results] == ["ok", "FAIL", "ok"]
    assert results[1].output.startswith("cannot run no-such-program-xyz: ")
    assert results[2].output == "fine\n"
    assert len(log_files(logs)) == 3


def test_the_results_come_in_the_given_order_and_each_gate_is_logged(tmp_path: Path) -> None:
    # "slow" ends only after "fourth" has: no bound on how fast the machine is.
    slow = py("slow", WAIT + "wait_for('fourth.done')\nprint('slow')")
    fourth = py("fourth", "open('fourth.done', 'w').close(); print('four')")
    gates = [ok("first", "one"), slow, fail("third", "three"), fourth]
    (tmp_path / "logs").mkdir()
    results = run_all(gates, tmp_path, tmp_path / "logs")
    assert [r.gate.name for r in results] == ["first", "slow", "third", "fourth"]
    assert [r.status for r in results] == ["ok", "ok", "FAIL", "ok"]
    logs = log_files(tmp_path / "logs")
    assert [path.read_text(encoding="utf-8") for path in logs] == [
        "one\n",
        "slow\n",
        "three\n",
        "four\n",
    ]


def test_the_first_gate_runs_alone_and_before_the_others(tmp_path: Path) -> None:
    first = py(
        "first",
        WAIT
        + "import time; time.sleep(0.2)\n"
        + "if any(n.startswith('started-') for n in os.listdir('.')): sys.exit(1)\n"
        + "open('first.done', 'w').close()\n",
    )
    other = (
        "{WAIT}\nopen('started-{n}', 'w').close()\n"
        "sys.exit(0 if os.path.exists('first.done') else 1)\n"
    )
    gates = [first] + [py(f"g{n}", other.format(WAIT=WAIT, n=n)) for n in range(3)]
    logs = tmp_path / "logs"
    logs.mkdir()
    results = run_all(gates, tmp_path, logs)
    assert [r.status for r in results] == ["ok", "ok", "ok", "ok"]


def test_a_failing_first_gate_skips_the_rest_and_runs_none_of_them(tmp_path: Path) -> None:
    gates = [
        fail("sync", "no network"),
        py("a", "open('a.ran', 'w').close()"),
        py("b", "open('b.ran', 'w').close()"),
    ]
    logs = tmp_path / "logs"
    logs.mkdir()
    results = run_all(gates, tmp_path, logs)
    assert [r.status for r in results] == ["FAIL", "skip", "skip"]
    assert [r.gate.name for r in results] == ["sync", "a", "b"]
    assert not (tmp_path / "a.ran").exists()
    assert not (tmp_path / "b.ran").exists()


def test_the_other_gates_run_at_the_same_time(tmp_path: Path) -> None:
    def waiting(mine: str, theirs: str) -> Gate:
        code = (
            WAIT
            + f"open({mine!r}, 'w').close()\n"
            + f"sys.exit(0 if wait_for({theirs!r}) else 1)\n"
        )
        return py(mine, code)

    gates = [ok("sync"), waiting("one.marker", "two.marker"), waiting("two.marker", "one.marker")]
    logs = tmp_path / "logs"
    logs.mkdir()
    results = run_all(gates, tmp_path, logs)
    assert [r.status for r in results] == ["ok", "ok", "ok"]


# --- summary --------------------------------------------------------------------


def test_the_summary_is_the_last_non_empty_line() -> None:
    assert summary(result("ruff check", "ok", 0.1, "first\nAll checks passed!\n\n  \n")) == (
        "All checks passed!"
    )


def test_the_summary_strips_equals_signs_and_spaces() -> None:
    output = "x\n===== 3 failed, 2 passed in 1.20s =====\n"
    assert summary(result("other", "FAIL", 1.2, output)) == "3 failed, 2 passed in 1.20s"


def test_the_pytest_summary_adds_the_total_line_with_spaces_collapsed() -> None:
    output = (
        "Name   Stmts   Miss Branch BrPart    Cover\n"
        "src/tq/a.py    10      0      2      0  100.00%\n"
        "TOTAL        3101      0    822      0  100.00%\n"
        "\n"
        "============ 1012 passed in 40.10s ============\n"
    )
    assert summary(result("pytest --cov", "ok", 41.2, output)) == (
        "1012 passed in 40.10s | TOTAL 3101 0 822 0 100.00%"
    )


def test_the_pytest_summary_adds_nothing_without_a_total_line() -> None:
    output = "no coverage here\n====== 5 passed in 1.00s ======\n"
    assert summary(result("pytest --cov", "ok", 1.0, output)) == "5 passed in 1.00s"


def test_only_pytest_gets_the_total_line() -> None:
    output = "TOTAL        3101      0    822      0  100.00%\ndone\n"
    assert summary(result("mypy", "ok", 1.0, output)) == "done"


# --- report -----------------------------------------------------------------------


def all_ok() -> list[Result]:
    return [
        result(gate.name, "ok", 0.9 + number, f"line\n{gate.name} fine\n")
        for number, gate in enumerate(GATES)
    ]


def test_the_report_has_one_line_per_gate_then_the_total(tmp_path: Path) -> None:
    results = all_ok()
    lines = report(results, tmp_path).splitlines()
    assert len(lines) == len(GATES) + 1
    assert lines[-1] == f"{len(GATES)} of {len(GATES)} gates passed. Logs: {tmp_path}"
    width = max(len(gate.name) for gate in GATES) + 2
    for line, found in zip(lines, results, strict=False):
        assert line.startswith("ok".ljust(5) + " " + found.gate.name.ljust(width)), line
        assert line.endswith(f"s  {found.gate.name} fine"), line


def test_the_report_aligns_status_names_and_times(tmp_path: Path) -> None:
    results = [
        result("short", "ok", 0.9, "fine\n"),
        result("a longer name", "FAIL", 41.24, "bad\n"),
    ]
    lines = report(results, tmp_path).splitlines()
    width = len("a longer name") + 2
    assert lines[0] == "ok".ljust(5) + " " + "short".ljust(width) + f"{0.9:6.1f}s" + "  fine"
    second = "FAIL".ljust(5) + " " + "a longer name".ljust(width) + f"{41.2:6.1f}s" + "  bad"
    assert lines[1] == second


def test_a_failed_gate_prints_its_last_thirty_lines_before_the_total(tmp_path: Path) -> None:
    output = "".join(f"row {n}\n" for n in range(1, 41))
    results = [result("good", "ok", 0.1, "fine\n"), result("bad", "FAIL", 0.2, output)]
    lines = report(results, tmp_path).splitlines()
    header = lines.index("--- bad (last 30 lines) ---")
    assert header == 2
    assert lines[header + 1 : header + 31] == [f"row {n}" for n in range(11, 41)]
    assert "row 10" not in lines
    assert lines[-1] == f"1 of 2 gates passed. Logs: {tmp_path}"
    assert len(lines) == header + 31 + 1


def test_a_short_output_is_printed_whole_and_a_passed_gate_has_no_tail(tmp_path: Path) -> None:
    results = [result("good", "ok", 0.1, "a\nb\n"), result("bad", "FAIL", 0.2, "x\ny\n")]
    text = report(results, tmp_path)
    assert "--- bad (last 30 lines) ---\nx\ny\n" in text
    assert "--- good" not in text


def test_every_failed_gate_gets_a_tail_in_order(tmp_path: Path) -> None:
    results = [
        result("one", "FAIL", 0.1, "one-out\n"),
        result("two", "ok", 0.1, "fine\n"),
        result("three", "FAIL", 0.1, "three-out\n"),
    ]
    text = report(results, tmp_path)
    assert text.index("--- one (last 30 lines) ---") < text.index("--- three (last 30 lines) ---")
    assert text.index("one-out") < text.index("--- three (last 30 lines) ---")
    assert text.index("three-out") < text.index("1 of 3 gates passed.")
    assert text.splitlines()[-1] == f"1 of 3 gates passed. Logs: {tmp_path}"


def test_skipped_gates_show_skip_without_time_or_summary_and_do_not_count(tmp_path: Path) -> None:
    results = [
        result("uv sync", "FAIL", 0.5, "no network\n"),
        result("mypy", "skip", 0.0, ""),
        result("pytest --cov", "skip", 0.0, ""),
    ]
    lines = report(results, tmp_path).splitlines()
    assert lines[1].rstrip() == "skip".ljust(5) + " mypy"
    assert lines[2].rstrip() == "skip".ljust(5) + " pytest --cov"
    assert "s  " not in lines[1]
    assert lines[-1] == f"0 of 3 gates passed. Logs: {tmp_path}"
    assert "--- mypy" not in "\n".join(lines)


# --- main -------------------------------------------------------------------------


def fakes(monkeypatch: pytest.MonkeyPatch, *gates: Gate) -> None:
    monkeypatch.setattr(run_gates, "GATES", tuple(gates))


def test_main_runs_the_gates_prints_the_report_and_exits_0(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fakes(monkeypatch, ok("uv sync", "synced"), ok("mypy", "Success: no issues"))
    logs = tmp_path / "out"
    assert main(["--logs", str(logs)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 3
    assert lines[0].startswith("ok    uv sync")
    assert lines[0].endswith("  synced")
    assert lines[1].endswith("  Success: no issues")
    assert lines[2] == f"2 of 2 gates passed. Logs: {logs}"
    assert [p.read_text(encoding="utf-8") for p in log_files(logs)] == [
        "synced\n",
        "Success: no issues\n",
    ]


def test_main_exits_1_when_a_gate_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fakes(monkeypatch, ok("uv sync"), fail("mypy", "error: bad"))
    assert main(["--logs", str(tmp_path / "out")]) == 1
    out = capsys.readouterr().out
    assert "--- mypy (last 30 lines) ---\nerror: bad\n" in out
    assert "1 of 2 gates passed." in out


def test_main_exits_1_and_skips_the_rest_when_uv_sync_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fakes(monkeypatch, fail("uv sync", "no network"), ok("mypy"))
    assert main(["--logs", str(tmp_path / "out")]) == 1
    out = capsys.readouterr().out
    assert "skip  mypy" in out
    assert "0 of 2 gates passed." in out


def test_main_without_logs_makes_a_new_temporary_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    fakes(monkeypatch, ok("uv sync", "synced"))
    assert main([]) == 0
    last = capsys.readouterr().out.splitlines()[-1]
    match = re.fullmatch(r"1 of 1 gates passed\. Logs: (.+)", last)
    assert match
    logs = Path(match[1])
    assert logs.parent == tmp_path
    assert logs.name.startswith("gates-")
    assert [p.read_text(encoding="utf-8") for p in log_files(logs)] == ["synced\n"]


def test_main_exits_2_on_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stop:
        main(["--no-such-option"])
    assert stop.value.code == 2
    assert "usage" in capsys.readouterr().err.lower()


# --- --changed (ADR-36, D3) ---------------------------------------------------------

PYTEST_GATE = Gate(run_gates.PYTEST, ("uv", "run", "pytest", "--cov", "--numprocesses=auto"))
PLAIN_PYTEST = ("uv", "run", "pytest", "--cov", "--numprocesses=auto", "--dist=loadfile")


def repo_with_changes(root: Path, *names: str) -> None:
    """A committed repository (one file) in which each of ``names`` is a new, untracked file."""
    git(root, "init", "-q")
    (root / "base.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "base")
    for name in names:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x\n", encoding="utf-8")


def spy_on_run_all(monkeypatch: pytest.MonkeyPatch) -> list[tuple[Gate, ...]]:
    """Replace ``run_all`` by a fake that records the gates it gets and passes them all."""
    seen: list[tuple[Gate, ...]] = []

    def fake(gates: Sequence[Gate], cwd: Path, logs: Path) -> list[Result]:
        seen.append(tuple(gates))
        return [Result(gate, "ok", 0.0, "fine\n") for gate in gates]

    monkeypatch.setattr(run_gates, "run_all", fake)
    return seen


def run_changed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *names: str,
) -> tuple[list[str], tuple[Gate, ...]]:
    repo = tmp_path / "repo"
    repo.mkdir()
    repo_with_changes(repo, *names)
    monkeypatch.chdir(repo)
    fakes(monkeypatch, ok("uv sync"), PYTEST_GATE, ok("mypy"))
    seen = spy_on_run_all(monkeypatch)
    assert main(["--changed", "--logs", str(tmp_path / "out")]) == 0
    return capsys.readouterr().out.splitlines(), seen[0]


@pytest.mark.parametrize(
    ("names", "line"),
    [
        (
            ("src/tq/a.py",),
            "Test sets: product, shared (selected by 1 changed file; coverage of tq only)",
        ),
        (
            ("scripts/b.py",),
            "Test sets: tooling, team, shared "
            "(selected by 1 changed file; coverage of scripts only)",
        ),
        (
            ("src/tq/a.py", "scripts/b.py"),
            "Test sets: product, tooling, team, shared (selected by 2 changed files)",
        ),
        (
            ("src/tq/a.py", "scripts/b.py", "docs/c.md", "docs/d.md"),
            "Test sets: all (selected by 4 changed files)",
        ),
        (
            ("scripts/b.py", "docs/c.md"),
            "Test sets: tooling, records, team, shared "
            "(selected by 2 changed files; coverage of scripts only)",
        ),
        (
            ("PLAN.md", "BACKLOG.md"),
            "Test sets: records, shared (selected by 2 changed files; no coverage)",
        ),
        (
            ("tests/team/unit/test_x.py",),
            "Test sets: team, shared (selected by 1 changed file; coverage of scripts/team only)",
        ),
        (
            ("src/tq/a.py", "tests/team/unit/test_x.py"),
            "Test sets: product, team, shared "
            "(selected by 2 changed files; coverage of tq and scripts/team only)",
        ),
        (("pyproject.toml",), "Test sets: all (selected by 1 changed file)"),
        (("src/tq/a.py", "uv.lock"), "Test sets: all (selected by 2 changed files)"),
        ((), "Test sets: all (no changed files)"),
    ],
)
def test_changed_prints_the_test_sets_line_before_the_gate_lines(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    names: tuple[str, ...],
    line: str,
) -> None:
    lines, _ = run_changed(tmp_path, monkeypatch, capsys, *names)
    assert lines[0] == line
    assert lines[1].startswith("ok    uv sync")


def test_changed_replaces_only_the_pytest_gate_argv_and_keeps_its_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _, gates = run_changed(tmp_path, monkeypatch, capsys, "PLAN.md")
    assert [gate.name for gate in gates] == ["uv sync", run_gates.PYTEST, "mypy"]
    assert gates[0] == ok("uv sync")
    assert gates[2] == ok("mypy")
    assert gates[1].argv == (
        "uv",
        "run",
        "pytest",
        "--no-cov",
        "--numprocesses=auto",
        "--dist=loadfile",
        "tests/records",
        "tests/shared",
    )


def test_changed_with_every_area_runs_the_plain_pytest_argv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _, gates = run_changed(tmp_path, monkeypatch, capsys, "uv.lock")
    assert gates[1].argv == PLAIN_PYTEST


def test_a_plain_run_prints_no_test_sets_line_and_runs_the_gates_unchanged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fakes(monkeypatch, ok("uv sync"), PYTEST_GATE)
    seen = spy_on_run_all(monkeypatch)
    assert main(["--logs", str(tmp_path / "out")]) == 0
    assert seen == [(ok("uv sync"), PYTEST_GATE)]
    assert "Test sets:" not in capsys.readouterr().out


def test_a_plain_run_runs_the_real_gates_tuple(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen = spy_on_run_all(monkeypatch)
    assert main(["--logs", str(tmp_path / "out")]) == 0
    assert seen == [GATES]


def test_changed_when_git_cannot_list_the_files_runs_every_set_and_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(run_gates, "changed_paths", lambda root: None)
    fakes(monkeypatch, ok("uv sync"), PYTEST_GATE, ok("mypy"))
    seen = spy_on_run_all(monkeypatch)
    assert main(["--changed", "--logs", str(tmp_path / "out")]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "Test sets: all (git could not list the changed files)"
    assert seen[0][1].argv == PLAIN_PYTEST


def test_sets_line_names_the_sets_and_the_coverage_of_a_selection() -> None:
    line = run_gates.sets_line(frozenset({"records"}), ["PLAN.md"])
    assert line == "Test sets: records, shared (selected by 1 changed file; no coverage)"


def test_the_changed_option_help_says_what_runs_in_full(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit):
        main(["--help"])
    text = " ".join(capsys.readouterr().out.split())
    assert (
        "pytest runs only the test sets your uncommitted changes select; "
        "the other gates run in full"
    ) in text


def test_changed_exits_1_when_a_gate_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    repo_with_changes(repo, "PLAN.md")
    monkeypatch.chdir(repo)
    fakes(monkeypatch, ok("uv sync"), fail("mypy", "error: bad"))
    assert main(["--changed", "--logs", str(tmp_path / "out")]) == 1
    assert capsys.readouterr().out.splitlines()[0].startswith("Test sets: records, shared")
