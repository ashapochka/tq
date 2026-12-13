"""Tests of the maker agents' lanes (ADR-19): where each may write, which commands it may run.

The test engineer writes only tests, the software engineer only source, the devops engineer
only scripts (minus the guard scripts) and the build files; all three may run only the gates
in read-only forms. These hooks catch accidents; the Lead's fingerprint of the other lane is
the real check.
"""

from pathlib import Path

import pytest

import guard_moves
from claude_guard import decide
from guard_makers import (
    _BASH,
    _PLAIN,
    CODE_ROOTS,
    MAKER_MODES,
    OPS_FILES,
    OPS_ROOTS,
    PROTECTED_SCRIPTS,
    REASONS,
    TEST_ROOTS,
)
from guard_moves import move_allowed, shadows_a_script, shadows_standard_library
from guard_ops import OPS_COMMANDS
from guard_search import SEARCH_REASON
from support.guard_asserts import assert_denied, assert_write_denied
from support.hook_payloads import PROJECT, bash, write

BASH_MODES = ["test-bash", "code-bash", "ops-bash"]


def kind(mode: str, payload: object, project: Path = PROJECT) -> str:
    return decide(mode, payload, project).kind


def rows(mode: str, rule: str, *items: str) -> list[object]:
    """Rows of (mode, item), each with an id naming the rule the row checks."""
    return [pytest.param(mode, item, id=f"{rule}, {mode}: {item}") for item in items]


# --- writes -------------------------------------------------------------------


@pytest.mark.parametrize("path", ["tests/unit/test_new.py", "tests/features/x.feature"])
def test_the_test_engineer_may_write_tests(path: str) -> None:
    assert kind("test-write", write(str(PROJECT / path))) == "allow", path


@pytest.mark.parametrize("path", ["src/tq/service.py", "src/tq/new.py", "src/tq/cli/x.py"])
def test_the_software_engineer_may_write_source_only(path: str) -> None:
    # D1: scripts/ moved to the devops engineer's lane.
    assert kind("code-write", write(str(PROJECT / path))) == "allow", path


WRITE_DENIED = [
    *rows(
        "test-write",
        "outside the test lane",
        "src/tq/service.py",
        "scripts/qa_run.py",
        "openspec/specs/x/spec.md",
        "pyproject.toml",
        "tests",
    ),
    *rows(
        "code-write",
        "outside the code lane",
        "tests/unit/test_service.py",
        "openspec/specs/x/spec.md",
        "openspec/changes/c/tasks.md",
        ".claude/agents/x.md",
        "pyproject.toml",
        "CLAUDE.md",
        "scripts/qa_run.py",
        "uv.lock",
        "src",
        "src/other.py",
    ),
]


@pytest.mark.parametrize(("mode", "path"), WRITE_DENIED)
def test_a_maker_may_not_write_outside_its_lane(mode: str, path: str) -> None:
    assert_write_denied(mode, str(PROJECT / path))


def test_a_symlink_out_of_a_lane_is_denied(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / "src" / "tq").mkdir(parents=True)
    (project / "tests").mkdir()
    (project / "src" / "tq" / "link").symlink_to(project / "tests")
    assert_write_denied("code-write", str(project / "src" / "tq" / "link" / "t.py"), project)
    assert kind("code-write", write(str(project / "src" / "tq" / "ok.py")), project) == "allow"


@pytest.mark.parametrize("mode", ["test-write", "code-write", "ops-write"])
def test_a_relative_or_missing_path_is_denied(mode: str) -> None:
    assert kind(mode, write("tests/unit/x.py")) == "deny"
    assert kind(mode, {"tool_name": "Write", "tool_input": {}}) == "deny"


# --- commands -------------------------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "uv run pytest",
        "uv run pytest tests/unit/test_service.py -q",
        "uv run pytest --cov",
        "uv run pytest --cov --numprocesses=auto",
        "uv run pytest --numprocesses=4 -q tests/unit/test_flow.py",
        "uv run pytest --cov --numprocesses=auto --dist=loadfile",
        "uv run ruff check --no-cache",
        "uv run ruff check --no-cache src/tq/service.py",
        "uv run ruff format --check --no-cache",
        "uv run ruff format --no-cache --diff src",
        "uv run mypy",
        "uv run python scripts/check_traceability.py",
        "uv run python scripts/check_traceability.py --change add-x",
        "uv run pytest -q -x -k 'list and not done' tests/unit",
        "uv run pytest -ra --tb=short --no-cov tests/unit/test_service.py::test_x",
        "uv run pytest --lf -vv",
        "uv run ruff check --no-cache --statistics --output-format=concise",
        "uv run mypy src/tq/service.py",
        "git status --short",
        "git diff HEAD",
        "git log --oneline -3",
    ],
)
@pytest.mark.parametrize("mode", ["test-bash"])  # the gate rules do not depend on the lane
def test_a_maker_may_run_the_gates_and_read_only_git(mode: str, command: str) -> None:
    assert kind(mode, bash(command)) == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "uv run ruff check --config fix=true",
        "uv run ruff check --output-file pyproject.toml",
        "uv run ruff check -o pyproject.toml",
        "uv run pytest --basetemp=docs",
        "uv run pytest --junitxml=x.xml",
        "uv run pytest --junit-xml x.xml",
        "uv run pytest -o addopts=",
        "uv run mypy --install-types --non-interactive",
        "uv run pytest --override-ini=addopts=",
        "uv run pytest -qo addopts=",
        "uv run pytest -c other.ini",
        "uv run pytest --rootdir=docs",
        "uv run pytest --confcutdir=docs",
        "uv run pytest --cov-config=x",
        "uv run pytest --cov-report=html:docs",
        "uv run pytest --debug=pyproject.toml",
        "uv run pytest -p no:cacheprovider",
        "uv run pytest -n auto",
        "uv run pytest --dist load",
        "uv run pytest --dist=load",
        "uv run mypy --html-report docs",
        "uv run mypy --cache-dir x",
        "uv run ruff check --cache-dir x",
        "uv run ruff check --select ALL",
        "uv run python scripts/check_traceability.py --root /tmp",
        "uv run ruff check --fix-only src",
        "uv run ruff check --unsafe-fixes",
        "uv run ruff check --add-noqa",
        "uv add requests",
        "uv sync",
        "uv run --with requests pytest",
        "uv run python -c 'print(1)'",
        "uv run python scripts/qa_run.py --all",
        "python3 -m pytest",
        "sed -i s/a/b/ tests/unit/test_x.py",
        "git diff --output=/tmp/x",
        "git commit -m x",
        "git checkout -- tests",
        "uv run pytest tests; rm -rf tests",
        "uv run pytest tests && rm -rf tests",
        "uv run pytest > out.txt",
        "uv run pytest $(echo tests)",
        "uv run pytest 'unclosed",
        pytest.param("", id="empty command"),
    ],
)
@pytest.mark.parametrize("mode", ["test-bash"])  # the gate rules do not depend on the lane
def test_a_maker_is_denied_every_other_command(mode: str, command: str) -> None:
    assert_denied(mode, command)


@pytest.mark.parametrize(
    "command",
    [
        "git ls-files tests",
        "git ls-files -z --others --exclude-standard",
        "uv run pytest --collect-only -q tests/unit/test_flow.py",
        "uv run pytest --co -q",
    ],
)
@pytest.mark.parametrize("mode", ["test-bash", "code-bash", "ops-bash"])
def test_every_maker_may_list_files_and_collect_tests(mode: str, command: str) -> None:
    assert kind(mode, bash(command)) == "allow", command


# --- the rtk prefix a hook may put before a command ------------------------------

RTK_PREFIXES = ["rtk ", "rtk bypass "]
RTK_ALLOWED = [
    "uv run pytest tests/unit/test_x.py -q",
    "uv run ruff check --no-cache",
    "uv run python scripts/run_gates.py --changed",
    "git status --short",
    "grep -rn x tests",
]


@pytest.mark.parametrize("command", RTK_ALLOWED)
@pytest.mark.parametrize("prefix", RTK_PREFIXES)
@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_command_with_an_rtk_prefix_is_judged_without_it(
    mode: str, prefix: str, command: str
) -> None:
    assert kind(mode, bash(prefix + command)) == "allow", prefix + command


@pytest.mark.parametrize(
    "command",
    [
        "rtk recall foo",
        "rtk proxy uv run pytest",
        "rtk",
        "rtk bypass",
        "rtk rtk git status",
        "rtk bypass rtk git status",
        "echo rtk git status",
        "RTK git status",
        "rtk uv run pytest tests | tail -5",
        "rtk sed -i s/a/b/ x",
        "rtk grep -rn x qa --pre=rm",
        "rtk grep x tests --hostname-bin=sh",
        "git rtk status",
        "rtkgit status",
    ],
)
@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_is_denied_a_wrong_rtk_prefix(mode: str, command: str) -> None:
    assert kind(mode, bash(command)) == "deny", command


def test_an_rtk_argument_is_not_stripped_from_a_format_command() -> None:
    # the shell would format ./rtk, outside the lane
    assert kind("test-bash", bash("uv run ruff format rtk tests/x.py")) == "deny"


def test_the_lane_check_still_applies_after_the_rtk_strip() -> None:
    command = "rtk uv run ruff format tests/x.py"
    assert kind("test-bash", bash(command)) == "allow"
    assert kind("code-bash", bash(command)) == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "uv run rtk pytest tests/unit/test_x.py -q",
        "uv run rtk ruff check --no-cache",
        "uv run rtk ruff format --check --no-cache",
        "uv run rtk mypy",
        "uv run rtk bypass pytest tests/unit/test_x.py -q",
    ],
)
@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_command_with_rtk_after_uv_run_is_judged_without_it(
    mode: str, command: str
) -> None:
    assert kind(mode, bash(command)) == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "uv run rtk",
        "uv run rtk recall foo",
        "uv run rtk rtk pytest",
        "uv run rtk pytest tests | tail -5",
        "rtk uv run rtk pytest tests/x.py -q",
        "uv run rtk ruff format --no-cache /etc/x.py",
    ],
)
@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_is_denied_a_wrong_rtk_after_uv_run(mode: str, command: str) -> None:
    assert kind(mode, bash(command)) == "deny", command


def test_a_file_listing_with_a_shell_operator_stays_denied() -> None:
    assert kind("test-bash", bash("git ls-files tests > x")) == "deny"


def test_the_deny_reason_names_the_collection_options() -> None:
    assert "--no-cov, --co, --collect-only, --lf," in _BASH


# --- the gate command, moving and deleting (B-43) -------------------------------------


def test_the_maker_modes_are_the_six_lane_modes() -> None:
    # D1: the devops engineer adds ops-write and ops-bash.
    assert MAKER_MODES == (
        "test-write",
        "code-write",
        "ops-write",
        "test-bash",
        "code-bash",
        "ops-bash",
    )


def test_the_lane_constants() -> None:
    assert TEST_ROOTS == ("tests",)
    assert CODE_ROOTS == ("src/tq",)
    assert OPS_ROOTS == ("scripts",)
    assert OPS_FILES == ("pyproject.toml", "uv.lock")


def test_the_reasons_of_the_three_lanes_word_for_word() -> None:
    assert REASONS["code-write"] == (
        "The software engineer may only write files under src/tq/, never tests, scripts, "
        "specs, configuration or build files."
    )
    assert REASONS["ops-write"] == (
        "The devops engineer may only write files under scripts/, pyproject.toml and uv.lock, "
        "never the guard scripts, tests, source, specs or other configuration."
    )
    assert REASONS["code-bash"] == f"The software engineer {_BASH}src/tq/{_PLAIN}"
    assert REASONS["ops-bash"] == (
        f"The devops engineer {_BASH}scripts/ (never the guard scripts); {OPS_COMMANDS}{_PLAIN}"
    )


def test_the_old_shared_bash_mode_no_longer_exists() -> None:
    # An unknown mode asks, so a hook that still names it is never an allow.
    assert kind("maker-bash", bash("uv run pytest")) == "ask"
    assert "maker-bash" not in REASONS


def test_the_protected_scripts_are_exactly_these() -> None:
    # D1: only the guard scripts are protected; the check scripts moved into the ops lane.
    assert PROTECTED_SCRIPTS == (
        "scripts/claude_guard.py",
        "scripts/guard_makers.py",
        "scripts/guard_moves.py",
        "scripts/guard_search.py",
        "scripts/guard_shell.py",
        "scripts/guard_ops.py",
        "scripts/guard_draft.py",
        "scripts/guard_phase.py",
        "scripts/guard_phase_record.py",
        "scripts/guard_phase_report.py",
        "scripts/guard_phase_steps.py",
        "scripts/guard_phase_words.py",
    )


def test_the_draft_and_phase_guards_are_protected_and_no_maker_may_write_them() -> None:
    # ADR-34, D9: the drafter's and the phase guard's four modules stay out of every maker's
    # lane, the devops engineer's too. The phase guard's words module is the last protected script.
    assert PROTECTED_SCRIPTS[-1] == "scripts/guard_phase_words.py"
    stems = ("guard_draft", "guard_phase", "guard_phase_record", "guard_phase_steps")
    for stem in (*stems, "guard_phase_words"):
        target = str(PROJECT / "scripts" / f"{stem}.py")
        for mode in ("test-write", "code-write", "ops-write"):
            assert kind(mode, write(target)) == "deny", (stem, mode)
        assert kind("ops-bash", bash(f"rm scripts/{stem}.py")) == "deny", stem
    assert kind("ops-bash", bash("uv run ruff format scripts/guard_draft.py")) == "deny"


def test_the_maker_guard_stays_within_the_size_limit() -> None:
    lines = (PROJECT / "scripts" / "guard_makers.py").read_text(encoding="utf-8").splitlines()
    assert len(lines) <= 200


@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_may_run_the_gate_command_with_no_options(mode: str) -> None:
    assert kind(mode, bash("uv run python scripts/run_gates.py")) == "allow"


@pytest.mark.parametrize("mode", ["test-bash"])  # the gate rules do not depend on the lane
@pytest.mark.parametrize(
    "command",
    [
        "uv run python scripts/run_gates.py --logs docs",
        "uv run python scripts/run_gates.py --logs=docs",
        "uv run python scripts/run_gates.py -h",
        "uv run python scripts/run_gates.py --help",
        "uv run python scripts/run_gates.py extra",
    ],
)
def test_a_maker_may_not_pass_options_to_the_gate_command(mode: str, command: str) -> None:
    assert_denied(mode, command)


@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_may_run_the_gate_command_with_changed(mode: str) -> None:
    assert kind(mode, bash("uv run python scripts/run_gates.py --changed")) == "allow"


@pytest.mark.parametrize("mode", BASH_MODES)
@pytest.mark.parametrize(
    "command",
    [
        "uv run python scripts/run_gates.py --changed extra",
        "uv run python scripts/run_gates.py --changed --logs x",
        "uv run python scripts/run_gates.py --logs x",
        "uv run python scripts/run_gates.py --changed=1",
        "uv run python scripts/run_gates.py extra --changed",
        "uv run python scripts/run_gates.py --changed --changed",
        "uv run python scripts/run_gates.py --changed; rm -rf tests",
    ],
)
def test_a_maker_may_not_add_other_words_to_changed(mode: str, command: str) -> None:
    assert_denied(mode, command)


def test_the_deny_reason_names_both_gate_commands() -> None:
    decision = decide("test-bash", bash("uv run python scripts/run_gates.py --logs x"), PROJECT)
    assert "uv run python scripts/run_gates.py --changed" in decision.reason
    assert "uv run python scripts/run_gates.py with no options" in decision.reason


TEST_LANE_MOVES = [
    "git mv tests/unit/a.py tests/unit/b.py",
    "git mv tests/unit/a.py tests/support/a.py",
    "git rm tests/unit/a.py",
    "git rm -q tests/unit/a.py",
    "git rm -f tests/unit/a.py tests/unit/b.py",
    "git rm -r tests/unit/old",
    "git rm -q -r -f -- tests/unit/old tests/unit/a.py",
    "git rm -- tests/unit/a.py",
    "rm tests/unit/a.py",
    "rm tests/unit/a.py tests/unit/b.py",
    f"git rm {PROJECT}/tests/unit/a.py",
    f"rm {PROJECT}/tests/unit/a.py",
]
CODE_LANE_MOVES = [
    "git mv src/tq/a.py src/tq/b.py",
    "git rm src/tq/a.py",
    "git rm -f src/tq/a.py src/tq/b.py",
    "git rm -r src/tq/cli",
    "git rm -q -r -f -- src/tq/cli src/tq/a.py",
    "rm src/tq/a.py",
    f"git rm {PROJECT}/src/tq/a.py",
]
OPS_LANE_MOVES = [
    "git mv scripts/a.py scripts/b.py",
    "git mv scripts/a.py scripts/qa_lib/a.py",
    "git rm -q scripts/a.py",
    "git rm -f scripts/a.py scripts/b.py",
    "git rm -r scripts/qa_lib",
    "git rm -q -r -f -- scripts/qa_lib scripts/a.py",
    "git rm -- scripts/a.py",
    "rm scripts/a.py",
    "rm scripts/a.py scripts/b.py",
    f"git rm {PROJECT}/scripts/a.py",
]


@pytest.mark.parametrize("command", TEST_LANE_MOVES)
def test_the_test_engineer_may_move_and_delete_in_the_test_lane(command: str) -> None:
    assert kind("test-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("command", CODE_LANE_MOVES)
def test_the_software_engineer_may_move_and_delete_in_the_code_lane(command: str) -> None:
    assert kind("code-bash", bash(command)) == "allow", command


@pytest.mark.parametrize(
    "command",
    [
        "git mv src/tq/a.py src/tq/b.py",
        "git rm -q -r -f -- src/tq/cli scripts/qa_lib",
        "rm scripts/a.py",
        f"git rm {PROJECT}/src/tq/a.py",
    ],
)
def test_the_test_engineer_may_not_move_or_delete_in_the_code_lane(command: str) -> None:
    assert_denied("test-bash", command)


@pytest.mark.parametrize(
    "command",
    [
        "git mv tests/unit/a.py tests/unit/b.py",
        "git rm -q -r -f -- tests/unit/old tests/unit/a.py",
        "rm tests/unit/a.py",
        f"git rm {PROJECT}/tests/unit/a.py",
        "git rm -q scripts/a.py",
        "rm scripts/a.py",
        "git mv scripts/a.py scripts/b.py",
        "git rm -r scripts/qa_lib",
    ],
)
def test_the_software_engineer_may_not_move_or_delete_in_the_test_or_ops_lane(
    command: str,
) -> None:
    assert_denied("code-bash", command)


MOVES_DENIED = [
    *rows(
        "test-bash",
        "outside the lane",
        "git rm -r tests",
        "git rm tests",
        "rm tests",
        "git mv tests tests/unit/old",
        "git mv tests/unit/a.py scripts/a.py",
        "git mv tests/unit/a.py ../a.py",
        "git mv tests/../src/tq/a.py tests/unit/a.py",
        "git rm tests/unit/a.py src/tq/a.py",
        "git rm -r tests/unit/../..",
        "git rm /etc/passwd",
    ),
    *rows("test-bash", "too few operands", "git rm", "git mv tests/unit/a.py", "rm"),
    *rows(
        "test-bash",
        "rm takes no options",
        "rm -r tests/unit/old",
        "rm -rf tests/unit/old",
        "rm -f tests/unit/a.py",
    ),
    *rows(
        "test-bash",
        "other options",
        "git rm --cached tests/unit/a.py",
        "git rm --force tests/unit/a.py",
        "git rm -n tests/unit/a.py",
        "git rm --pathspec-from-file=x tests/unit/a.py",
        "git mv -f tests/unit/a.py tests/unit/b.py",
        "git mv -k tests/unit/a.py tests/unit/b.py",
    ),
    *rows("test-bash", "shell operator", "rm tests/unit/`x`.py"),
    *rows("test-bash", "unreadable path", "rm 'tests/unit/unclosed"),
    *rows(
        "code-bash",
        "outside the lane",
        "git rm -r src/tq",
        "git rm -r scripts",
        "git rm -r src",
        "git rm src",
        "git mv scripts/a.py tests/a.py",
        "git mv src/tq/a.py src/other.py",
        "rm scripts",
        "git rm scripts/a.py tests/unit/a.py",
        "git rm ~/x",
    ),
    *rows("code-bash", "other options", "git rm --cached src/tq/a.py"),
    *rows("ops-bash", "rm takes no options", "rm -rf scripts/qa_lib"),
]


@pytest.mark.parametrize(("mode", "command"), MOVES_DENIED)
def test_moves_and_deletes_outside_the_lane_or_with_other_options_are_denied(
    mode: str, command: str
) -> None:
    assert_denied(mode, command)


@pytest.mark.parametrize("script", PROTECTED_SCRIPTS)
@pytest.mark.parametrize("verb", ["git rm", "git rm -f", "rm"])
def test_the_software_engineer_may_not_delete_a_protected_script(verb: str, script: str) -> None:
    assert_denied("code-bash", f"{verb} {script}")


@pytest.mark.parametrize("script", PROTECTED_SCRIPTS)
def test_the_software_engineer_may_not_move_a_protected_script(script: str) -> None:
    assert_denied("code-bash", f"git mv {script} scripts/other.py")
    assert_denied("code-bash", f"git mv scripts/other.py {script}")
    assert_denied("code-bash", f"git rm -r -- {script}")


def test_a_symlink_out_of_the_lane_cannot_carry_a_delete(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / "src" / "tq").mkdir(parents=True)
    (project / "tests").mkdir()
    (project / "src" / "tq" / "link").symlink_to(project / "tests")
    inside = str(project / "src" / "tq" / "link" / "t.py")
    assert_denied("code-bash", f"git rm {inside}", project)
    assert_denied("code-bash", f"rm {inside}", project)
    assert kind("code-bash", bash(f"git rm {project}/src/tq/ok.py"), project) == "allow"


@pytest.mark.parametrize("command", OPS_LANE_MOVES)
def test_the_devops_engineer_may_move_and_delete_in_scripts(command: str) -> None:
    assert kind("ops-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("script", PROTECTED_SCRIPTS)
def test_the_devops_engineer_may_not_move_or_delete_a_guard_script(script: str) -> None:
    assert_denied("ops-bash", f"rm {script}")
    assert_denied("ops-bash", f"git rm -f {script}")
    assert_denied("ops-bash", f"git mv {script} scripts/other.py")
    assert_denied("ops-bash", f"git mv scripts/other.py {script}")


@pytest.mark.parametrize(
    "command",
    [
        "git rm -r scripts",
        "git rm scripts",
        "rm scripts",
        "git rm src/tq/a.py",
        "git rm tests/unit/a.py",
        "git mv scripts/a.py src/tq/a.py",
        "git rm pyproject.toml",
        "rm uv.lock",
    ],
)
def test_the_devops_engineer_is_denied_moves_outside_scripts(command: str) -> None:
    assert_denied("ops-bash", command)


GLOB_DENIED = [
    *rows(
        "test-bash",
        "glob",
        "git rm tests/unit/*.py",
        "rm tests/unit/test_?.py",
        "git rm tests/unit/test_[ab].py",
        "git mv tests/unit/a.py tests/unit/b*.py",
        "git rm 'tests/unit/a\\b.py'",
    ),
    *rows(
        "code-bash",
        "glob",
        "git rm src/tq/*.py",
        "git mv src/tq/a.py src/tq/b?.py",
        "rm src/tq/a]b.py",
    ),
    *rows("ops-bash", "glob", "git rm scripts/*.py"),
]


@pytest.mark.parametrize(("mode", "command"), GLOB_DENIED)
def test_a_glob_path_is_denied_in_its_own_lane(mode: str, command: str) -> None:
    # F-01: bash or git would expand the pattern after the check.
    assert_denied(mode, command)


def test_the_devops_engineer_may_not_write_a_stdlib_name_in_scripts() -> None:
    # F-03: scripts/ is first on sys.path in the Lead's runs, so such a file would shadow.
    # The flat name (scripts/hashlib.py) is checked by the any-extension test further down.
    assert_write_denied("ops-write", str(PROJECT / "scripts/json/x.py"))


@pytest.mark.parametrize("path", ["scripts/qa_lib/hashlib.py", "scripts/hashlibx.py"])
def test_a_stdlib_name_outside_the_top_of_scripts_is_still_writable(path: str) -> None:
    assert kind("ops-write", write(str(PROJECT / path))) == "allow", path


def test_a_stdlib_name_under_source_is_still_writable() -> None:
    assert kind("code-write", write(str(PROJECT / "src/tq/json.py"))) == "allow"


@pytest.mark.parametrize(
    "command",
    [
        "git rm scripts/json/x.py",
        "git rm -r scripts/json",
        "git mv scripts/hashlib.py scripts/a.py",
        "git mv scripts/a.py scripts/json/a.py",
    ],
)
def test_the_devops_engineer_may_not_move_or_delete_a_stdlib_name_in_scripts(
    command: str,
) -> None:
    assert_denied("ops-bash", command)


def test_a_stdlib_name_elsewhere_may_still_be_moved_and_deleted() -> None:
    assert kind("code-bash", bash("git rm src/tq/json.py")) == "allow"
    assert kind("ops-bash", bash("rm scripts/qa_lib/hashlib.py")) == "allow"
    assert kind("test-bash", bash("git rm tests/unit/json.py")) == "allow"
    assert kind("test-bash", bash("git mv tests/unit/json.py tests/hashlib/a.py")) == "allow"


def test_a_folder_that_holds_a_protected_script_is_not_deletable_directly() -> None:
    # F-07: the direct case; the mutation is_relative_to(target) -> == target.
    words = ["git", "rm", "-r", "scripts/lib"]
    assert not move_allowed(words, PROJECT, CODE_ROOTS, ("scripts/lib/guard.py",))
    assert move_allowed(words, PROJECT, OPS_ROOTS, ("scripts/other/guard.py",))


@pytest.mark.parametrize("mode", ["test-write", "code-write", "ops-write", *BASH_MODES])
@pytest.mark.parametrize("payload", [[1, 2], {"tool_input": 5}])
def test_malformed_input_is_denied(mode: str, payload: object) -> None:
    assert kind(mode, payload) == "deny"


@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_command_that_is_not_a_string_is_denied(mode: str) -> None:
    assert kind(mode, {"tool_input": {"command": 5}}) == "deny"


# --- D4: ruff's writing forms on the maker's own paths ----------------------------------

TEST_RUFF_WRITES = [
    "uv run ruff check --fix tests/unit/test_a.py",
    "uv run ruff check --fix --no-cache --show-fixes --statistics tests/unit tests/support/a.py",
    "uv run ruff check --fix --select=E,F tests/unit/test_a.py",
    "uv run ruff format tests/unit/test_a.py",
    "uv run ruff format --no-cache tests/unit/test_a.py tests/support/b.py",
]
CODE_RUFF_WRITES = [
    "uv run ruff check --fix src/tq/service.py",
    "uv run ruff check --fix --no-cache --show-fixes --statistics src/tq/cli src/tq/a.py",
    "uv run ruff check --fix --select=I src/tq/cli",
    "uv run ruff format src/tq/service.py",
    "uv run ruff format --no-cache src/tq/a.py src/tq/cli",
]
OPS_RUFF_WRITES = [
    "uv run ruff check --fix scripts/qa_run.py",
    "uv run ruff check --fix --no-cache --show-fixes --statistics scripts/qa_lib scripts/a.py",
    "uv run ruff check --fix --select=I scripts/qa_lib",
    "uv run ruff format scripts/qa_run.py",
    "uv run ruff format --no-cache scripts/qa_run.py scripts/qa_lib",
]


@pytest.mark.parametrize("command", OPS_RUFF_WRITES)
def test_the_devops_engineer_may_run_ruffs_writing_forms_on_scripts(command: str) -> None:
    assert kind("ops-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("command", OPS_RUFF_WRITES)
def test_the_software_engineer_may_not_run_ruffs_writing_forms_on_scripts(command: str) -> None:
    assert_denied("code-bash", command)


@pytest.mark.parametrize(
    "command",
    [
        "uv run ruff check --fix src/tq/a.py",
        "uv run ruff format src/tq/a.py",
        "uv run ruff format tests/unit/a.py",
        "uv run ruff format scripts",
        "uv run ruff format scripts/claude_guard.py",
        "uv run ruff check --fix scripts/guard_ops.py",
        "uv run ruff format scripts/qa_run.py scripts/guard_shell.py",
        "uv run ruff format --no-cache",
    ],
)
def test_the_devops_engineer_is_denied_ruff_writes_outside_scripts_or_on_guards(
    command: str,
) -> None:
    assert_denied("ops-bash", command)


@pytest.mark.parametrize("command", TEST_RUFF_WRITES)
def test_the_test_engineer_may_run_ruffs_writing_forms_on_test_paths(command: str) -> None:
    assert kind("test-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("command", CODE_RUFF_WRITES)
def test_the_software_engineer_may_run_ruffs_writing_forms_on_code_paths(command: str) -> None:
    assert kind("code-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("command", CODE_RUFF_WRITES)
def test_the_test_engineer_may_not_run_ruffs_writing_forms_on_code_paths(command: str) -> None:
    assert_denied("test-bash", command)


@pytest.mark.parametrize("command", TEST_RUFF_WRITES)
def test_the_software_engineer_may_not_run_ruffs_writing_forms_on_test_paths(command: str) -> None:
    assert_denied("code-bash", command)


RUFF_WRITES_DENIED = [
    *rows(
        "test-bash",
        "no path in the lane",
        "uv run ruff check --fix --no-cache",
        "uv run ruff format --no-cache",
        "uv run ruff format tests/unit/a.py scripts/a.py",
        "uv run ruff format ../a.py",
        "uv run ruff check --fix tests",
        "uv run ruff format tests/",
    ),
    *rows(
        "test-bash",
        "glob",
        "uv run ruff check --fix tests/unit/*.py",
        "uv run ruff format tests/unit/test_?.py",
        "uv run ruff format tests/unit/test_[ab].py",
    ),
    *rows(
        "test-bash",
        "other options",
        "uv run ruff check --fix --unsafe-fixes tests/unit/a.py",
        "uv run ruff check --fix --preview tests/unit/a.py",
        "uv run ruff check --fix --select ALL tests/unit/a.py",
        "uv run ruff check --fix --output-format=concise tests/unit/a.py",
        "uv run ruff check --fix --config fix=true tests/unit/a.py",
        "uv run ruff check --fix --add-noqa tests/unit/a.py",
        "uv run ruff format --preview tests/unit/a.py",
        "uv run ruff format --config tests/ruff.toml tests/unit/a.py",
        "uv run ruff format --output-file tests/out.txt tests/unit/a.py",
    ),
    *rows(
        "code-bash",
        "no path in the lane",
        "uv run ruff format src/tq/a.py tests/unit/a.py",
        "uv run ruff check --fix src/tq",
        "uv run ruff format src",
    ),
    *rows("code-bash", "glob", "uv run ruff check --fix src/tq/*.py"),
    *rows("ops-bash", "stdlib stem", "uv run ruff format scripts/json.pyc"),
]


@pytest.mark.parametrize(("mode", "command"), RUFF_WRITES_DENIED)
def test_ruffs_writing_forms_are_denied_without_a_path_in_the_lane_or_with_other_options(
    mode: str, command: str
) -> None:
    assert_denied(mode, command)


@pytest.mark.parametrize("mode", BASH_MODES)
@pytest.mark.parametrize(
    "command",
    [
        "uv run ruff format --check --no-cache tests/unit/a.py",
        "uv run ruff format --diff src/tq/a.py",
        "uv run ruff format --check src",
        "uv run ruff check --no-cache tests/unit/a.py",
        "uv run ruff check --statistics --show-fixes src/tq/service.py",
    ],
)
def test_ruffs_reading_forms_are_unchanged_and_take_any_path(mode: str, command: str) -> None:
    assert kind(mode, bash(command)) == "allow", command


@pytest.mark.parametrize("mode", ["test-bash", "code-bash"])
def test_the_bash_reason_names_ruffs_writing_forms(mode: str) -> None:
    assert (
        "uv run mypy; uv run ruff check --fix or uv run ruff format on paths inside the lane; "
        "uv run python scripts/check_traceability.py"
    ) in REASONS[mode]


# --- D10: one read-only search ----------------------------------------------------------


@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_may_run_one_read_only_search(mode: str) -> None:
    assert kind(mode, bash("grep -rn 'a|b' src")) == "allow"


@pytest.mark.parametrize("mode", BASH_MODES)
def test_a_maker_may_not_pipe_or_act_in_a_search(mode: str) -> None:
    assert kind(mode, bash("grep a | head")) == "deny"


@pytest.mark.parametrize("mode", BASH_MODES)
def test_the_bash_reason_ends_with_the_search_text(mode: str) -> None:
    assert REASONS[mode].endswith(f"; or {SEARCH_REASON}.")
    assert "as one plain command without shell operators; or " in REASONS[mode]


# --- D5 and ADR-39 rule 2: any extension counts for a standard-library name at the top of
# scripts/ and of the team core's folder, a second import root ---------------------------


def test_the_move_guard_knows_the_two_roots() -> None:
    assert guard_moves.SCRIPTS_ROOT == "scripts"
    assert guard_moves.CORE_ROOT == "scripts/team"


@pytest.mark.parametrize("folder", ["scripts", "scripts/team"])
@pytest.mark.parametrize(
    "name", ["hashlib.py", "json", "json.pyc", "json.cpython-311-x86_64-linux-gnu.so"]
)
def test_a_stdlib_name_with_any_extension_at_the_top_of_a_script_folder_is_refused(
    folder: str, name: str
) -> None:
    # Boundary guard; the mutation first.split(".", 1)[0] -> first.removesuffix(".py") fails it.
    target = PROJECT / folder / name
    assert shadows_standard_library(target, PROJECT)
    assert_write_denied("ops-write", str(target))
    assert_denied("ops-bash", f"rm {folder}/{name}")
    assert_denied("ops-bash", f"git mv scripts/a.py {folder}/{name}")


@pytest.mark.parametrize(
    ("folder", "name"),
    [
        pytest.param("scripts", "jsonx.pyc", id="scripts: a longer stem with an extension"),
        pytest.param(
            "scripts",
            "toolx.cpython-311-x86_64-linux-gnu.so",
            id="scripts: a longer extension stem",
        ),
        pytest.param("scripts/team", "team_lib/hashlib.py", id="core: deeper than the first part"),
        pytest.param("scripts/team", "jsonx.py", id="core: a longer stem"),
        pytest.param("scripts/team", "toolx.pyc", id="core: a longer stem with an extension"),
    ],
)
def test_a_name_that_is_not_a_top_level_stdlib_stem_is_not_a_shadow(folder: str, name: str) -> None:
    target = PROJECT / folder / name
    assert not shadows_standard_library(target, PROJECT)
    assert kind("ops-write", write(str(target))) == "allow", name


# --- ADR-39 rule 2: a target may not take the stem of a module or package of either root ---


def make_core(tmp_path: Path) -> None:
    """Two import roots: core module agent.py, package team_lib/, top module scripts/tool.py."""
    (tmp_path / "scripts" / "team" / "team_lib").mkdir(parents=True)
    (tmp_path / "scripts" / "team" / "agent.py").write_text("")
    (tmp_path / "scripts" / "tool.py").write_text("")


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("agent/x.py", id="a package replacing the core module"),
        pytest.param("agent.pyc", id="a compiled file of the core module"),
        pytest.param("tool.py", id="a flat name colliding with scripts/tool.py"),
        pytest.param("tool/x.py", id="a package colliding with scripts/tool.py"),
        pytest.param("tool.cpython-311-x86_64-linux-gnu.so", id="an extension of tool"),
    ],
)
def test_a_core_target_with_the_stem_of_a_module_of_either_root_is_refused(
    tmp_path: Path, name: str
) -> None:
    make_core(tmp_path)
    assert shadows_a_script(tmp_path / "scripts" / "team" / name, tmp_path)


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("agent.py", id="the existing core module itself"),
        pytest.param("fresh.py", id="a fresh name"),
        pytest.param("team_lib/agent.py", id="deeper than the first part"),
    ],
)
def test_a_core_target_that_takes_no_stem_of_either_root_is_allowed(
    tmp_path: Path, name: str
) -> None:
    make_core(tmp_path)
    assert not shadows_a_script(tmp_path / "scripts" / "team" / name, tmp_path)


@pytest.mark.parametrize(
    ("package", "name"),
    [
        pytest.param("scripts/team/team_lib", "scripts/team/team_lib.py", id="core module"),
        pytest.param("scripts/qa_lib", "scripts/team/qa_lib/x.py", id="core package"),
        pytest.param("scripts/qa_lib", "scripts/qa_lib.py", id="module of a package"),
        pytest.param("scripts/team/team_lib", "scripts/team_lib/x.py", id="top package"),
    ],
)
def test_a_target_with_the_stem_of_a_package_folder_of_either_root_is_refused(
    tmp_path: Path, package: str, name: str
) -> None:
    """A package folder at the top of either root shadows a module or package of the same stem
    (ADR-39 rule 2)."""
    (tmp_path / package).mkdir(parents=True)
    assert shadows_a_script(tmp_path / name, tmp_path)


@pytest.mark.parametrize(
    ("package", "name"),
    [
        pytest.param("scripts/team/team_lib", "scripts/team/team_lib/x.py", id="itself"),
        pytest.param("scripts/qa_lib", "scripts/qa_lib/x.py", id="a file inside"),
    ],
)
def test_a_target_inside_its_own_package_folder_is_allowed(
    tmp_path: Path, package: str, name: str
) -> None:
    (tmp_path / package).mkdir(parents=True)
    assert not shadows_a_script(tmp_path / name, tmp_path)
