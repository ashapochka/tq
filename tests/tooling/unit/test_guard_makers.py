"""Tests of the maker agents' lanes (ADR-19): where each may write, which commands it may run.

The test engineer writes only tests, the software engineer only source and scripts (minus
the guard and gate scripts), and both may run only the gates in read-only forms. These
hooks catch accidents; the Lead's fingerprint of the other lane is the real check.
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
from support.hook_payloads import PROJECT, bash, write

BASH_MODES = ["test-bash", "code-bash", "ops-bash"]


def kind(mode: str, payload: object, project: Path = PROJECT) -> str:
    return decide(mode, payload, project).kind


# --- writes -------------------------------------------------------------------


@pytest.mark.parametrize("path", ["tests/unit/test_new.py", "tests/features/x.feature"])
def test_the_test_engineer_may_write_tests(path: str) -> None:
    for tool in ("Write", "Edit"):
        assert kind("test-write", write(str(PROJECT / path), tool)) == "allow", path


@pytest.mark.parametrize(
    "path",
    [
        "src/tq/service.py",
        "scripts/qa_run.py",
        "openspec/specs/x/spec.md",
        "pyproject.toml",
        "tests",
    ],
)
def test_the_test_engineer_may_not_write_elsewhere(path: str) -> None:
    decision = decide("test-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert "test engineer" in decision.reason


@pytest.mark.parametrize("path", ["src/tq/service.py", "src/tq/new.py", "src/tq/cli/x.py"])
def test_the_software_engineer_may_write_source_only(path: str) -> None:
    # D1: scripts/ moved to the devops engineer's lane.
    for tool in ("Write", "Edit"):
        assert kind("code-write", write(str(PROJECT / path), tool)) == "allow", path


@pytest.mark.parametrize(
    "path",
    [
        "tests/unit/test_service.py",
        "openspec/specs/x/spec.md",
        "openspec/changes/c/tasks.md",
        ".claude/agents/x.md",
        "pyproject.toml",
        "CLAUDE.md",
        "scripts/claude_guard.py",
        "scripts/guard_makers.py",
        "scripts/guard_shell.py",
        "scripts/check_traceability.py",
        "scripts/run_gates.py",
        "scripts/lane_fingerprint.py",
        "scripts/guard_moves.py",
        "scripts/qa_run.py",
        "scripts/qa_lib/files.py",
        "uv.lock",
        "src",
        "src/other.py",
    ],
)
def test_the_software_engineer_may_not_write_tests_specs_guards_or_gates(path: str) -> None:
    decision = decide("code-write", write(str(PROJECT / path)), PROJECT)
    assert decision.kind == "deny", path
    assert "software engineer" in decision.reason


def test_a_symlink_out_of_a_lane_is_denied(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / "src" / "tq").mkdir(parents=True)
    (project / "tests").mkdir()
    (project / "src" / "tq" / "link").symlink_to(project / "tests")
    assert (
        kind("code-write", write(str(project / "src" / "tq" / "link" / "t.py")), project) == "deny"
    )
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
        "uv run ruff check --fix",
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
        "uv run ruff format",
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
        "",
    ],
)
@pytest.mark.parametrize("mode", ["test-bash"])  # the gate rules do not depend on the lane
def test_a_maker_is_denied_every_other_command(mode: str, command: str) -> None:
    decision = decide(mode, bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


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


def test_the_new_guard_scripts_are_protected() -> None:
    for script in (
        "scripts/run_gates.py",
        "scripts/lane_fingerprint.py",
        "scripts/guard_moves.py",
        "scripts/flow.py",
        "scripts/flow_steps.py",
        "scripts/flow_red.py",
        "scripts/guard_search.py",
    ):
        assert kind("code-write", write(str(PROJECT / script))) == "deny", script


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
    decision = decide(mode, bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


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
    assert kind(mode, bash(command)) == "deny", command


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
    decision = decide("test-bash", bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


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
    decision = decide("code-bash", bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


@pytest.mark.parametrize(
    ("mode", "command"),
    [
        ("test-bash", "git rm -r tests"),
        ("test-bash", "git rm -r tests/"),
        ("test-bash", "git rm tests"),
        ("test-bash", "git mv tests tests/unit/old"),
        ("test-bash", "git mv tests/unit/a.py scripts/a.py"),
        ("test-bash", "git mv tests/unit/a.py ../a.py"),
        ("test-bash", "git mv tests/../src/tq/a.py tests/unit/a.py"),
        ("test-bash", "git rm tests/unit/a.py src/tq/a.py"),
        ("test-bash", "git rm -r tests/unit/../.."),
        ("test-bash", "git rm /etc/passwd"),
        ("test-bash", "git rm"),
        ("test-bash", "git mv tests/unit/a.py"),
        ("test-bash", "rm"),
        ("test-bash", "rm -r tests/unit/old"),
        ("test-bash", "rm -rf tests/unit/old"),
        ("test-bash", "rm -f tests/unit/a.py"),
        ("test-bash", "rm tests"),
        ("test-bash", "git rm --cached tests/unit/a.py"),
        ("test-bash", "git rm --force tests/unit/a.py"),
        ("test-bash", "git rm -n tests/unit/a.py"),
        ("test-bash", "git rm --pathspec-from-file=x tests/unit/a.py"),
        ("test-bash", "git mv -f tests/unit/a.py tests/unit/b.py"),
        ("test-bash", "git mv -k tests/unit/a.py tests/unit/b.py"),
        ("test-bash", "rm tests/unit/`x`.py"),
        ("test-bash", "rm 'tests/unit/unclosed"),
        ("code-bash", "git rm -r src/tq"),
        ("code-bash", "git rm -r src/tq/"),
        ("code-bash", "git rm -r scripts"),
        ("code-bash", "git rm -r src"),
        ("code-bash", "git rm src"),
        ("code-bash", "git mv scripts/a.py tests/a.py"),
        ("code-bash", "git mv src/tq/a.py src/other.py"),
        ("code-bash", "git rm -r scripts/../tests"),
        ("code-bash", "rm -r scripts/qa_lib"),
        ("code-bash", "rm -rf scripts/qa_lib"),
        ("code-bash", "rm scripts"),
        ("code-bash", "git rm --cached src/tq/a.py"),
        ("code-bash", "git rm scripts/a.py tests/unit/a.py"),
        ("code-bash", "git rm ~/x"),
    ],
)
def test_moves_and_deletes_outside_the_lane_or_with_other_options_are_denied(
    mode: str, command: str
) -> None:
    decision = decide(mode, bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


@pytest.mark.parametrize("script", PROTECTED_SCRIPTS)
@pytest.mark.parametrize("verb", ["git rm", "git rm -f", "rm"])
def test_the_software_engineer_may_not_delete_a_protected_script(verb: str, script: str) -> None:
    assert kind("code-bash", bash(f"{verb} {script}")) == "deny", script


@pytest.mark.parametrize("script", PROTECTED_SCRIPTS)
def test_the_software_engineer_may_not_move_a_protected_script(script: str) -> None:
    assert kind("code-bash", bash(f"git mv {script} scripts/other.py")) == "deny"
    assert kind("code-bash", bash(f"git mv scripts/other.py {script}")) == "deny"
    assert kind("code-bash", bash(f"git rm -r -- {script}")) == "deny"


def test_a_symlink_out_of_the_lane_cannot_carry_a_delete(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / "src" / "tq").mkdir(parents=True)
    (project / "tests").mkdir()
    (project / "src" / "tq" / "link").symlink_to(project / "tests")
    inside = str(project / "src" / "tq" / "link" / "t.py")
    assert kind("code-bash", bash(f"git rm {inside}"), project) == "deny"
    assert kind("code-bash", bash(f"rm {inside}"), project) == "deny"
    assert kind("code-bash", bash(f"git rm {project}/src/tq/ok.py"), project) == "allow"


@pytest.mark.parametrize("command", OPS_LANE_MOVES)
def test_the_devops_engineer_may_move_and_delete_in_scripts(command: str) -> None:
    assert kind("ops-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("script", PROTECTED_SCRIPTS)
def test_the_devops_engineer_may_not_move_or_delete_a_guard_script(script: str) -> None:
    for command in (
        f"rm {script}",
        f"git rm -f {script}",
        f"git mv {script} scripts/other.py",
        f"git mv scripts/other.py {script}",
    ):
        assert kind("ops-bash", bash(command)) == "deny", command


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
        "git rm scripts/*.py",
        "rm -rf scripts/qa_lib",
        "rm scripts/hashlib.py",
        "git mv scripts/a.py scripts/json/a.py",
    ],
)
def test_the_devops_engineer_is_denied_moves_outside_scripts(command: str) -> None:
    decision = decide("ops-bash", bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "devops engineer" in decision.reason


@pytest.mark.parametrize(
    ("mode", "command"),
    [
        ("test-bash", "git rm tests/unit/*.py"),
        ("code-bash", "git rm src/tq/*.py"),
        ("code-bash", "rm scripts/qa_*.py"),
        ("test-bash", "rm tests/unit/test_?.py"),
        ("test-bash", "git rm tests/unit/test_[ab].py"),
        ("test-bash", "git mv tests/unit/a.py tests/unit/b*.py"),
        ("code-bash", "git mv src/tq/a.py src/tq/b?.py"),
        ("test-bash", "git rm 'tests/unit/a\\b.py'"),
        ("code-bash", "rm scripts/a]b.py"),
    ],
)
def test_a_glob_path_is_denied_in_its_own_lane(mode: str, command: str) -> None:
    # F-01: bash or git would expand the pattern after the check.
    decision = decide(mode, bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


@pytest.mark.parametrize("path", ["scripts/hashlib.py", "scripts/json/x.py"])
def test_the_devops_engineer_may_not_write_a_stdlib_name_in_scripts(path: str) -> None:
    # F-03: scripts/ is first on sys.path in the Lead's runs, so such a file would shadow.
    assert kind("ops-write", write(str(PROJECT / path))) == "deny", path


@pytest.mark.parametrize("path", ["scripts/qa_lib/hashlib.py", "scripts/hashlibx.py"])
def test_a_stdlib_name_outside_the_top_of_scripts_is_still_writable(path: str) -> None:
    assert kind("ops-write", write(str(PROJECT / path))) == "allow", path


def test_a_stdlib_name_under_source_is_still_writable() -> None:
    assert kind("code-write", write(str(PROJECT / "src/tq/json.py"))) == "allow"


@pytest.mark.parametrize(
    "command",
    [
        "rm scripts/hashlib.py",
        "git rm scripts/json/x.py",
        "git rm -r scripts/json",
        "git mv scripts/a.py scripts/hashlib.py",
        "git mv scripts/hashlib.py scripts/a.py",
        "git mv src/tq/a.py scripts/json/a.py",
    ],
)
def test_the_devops_engineer_may_not_move_or_delete_a_stdlib_name_in_scripts(
    command: str,
) -> None:
    assert kind("ops-bash", bash(command)) == "deny", command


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
    assert kind("code-bash", bash(command)) == "deny", command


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
    assert kind("ops-bash", bash(command)) == "deny", command


@pytest.mark.parametrize("command", TEST_RUFF_WRITES)
def test_the_test_engineer_may_run_ruffs_writing_forms_on_test_paths(command: str) -> None:
    assert kind("test-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("command", CODE_RUFF_WRITES)
def test_the_software_engineer_may_run_ruffs_writing_forms_on_code_paths(command: str) -> None:
    assert kind("code-bash", bash(command)) == "allow", command


@pytest.mark.parametrize("command", CODE_RUFF_WRITES)
def test_the_test_engineer_may_not_run_ruffs_writing_forms_on_code_paths(command: str) -> None:
    assert kind("test-bash", bash(command)) == "deny", command


@pytest.mark.parametrize("command", TEST_RUFF_WRITES)
def test_the_software_engineer_may_not_run_ruffs_writing_forms_on_test_paths(command: str) -> None:
    assert kind("code-bash", bash(command)) == "deny", command


@pytest.mark.parametrize(
    ("mode", "command"),
    [
        ("test-bash", "uv run ruff check --fix --no-cache"),
        ("test-bash", "uv run ruff format --no-cache"),
        ("test-bash", "uv run ruff format tests/unit/a.py scripts/a.py"),
        ("test-bash", "uv run ruff format ../a.py"),
        ("test-bash", "uv run ruff check --fix tests"),
        ("test-bash", "uv run ruff format tests/"),
        ("test-bash", "uv run ruff check --fix tests/unit/*.py"),
        ("test-bash", "uv run ruff format tests/unit/test_?.py"),
        ("test-bash", "uv run ruff format tests/unit/test_[ab].py"),
        ("test-bash", "uv run ruff check --fix --unsafe-fixes tests/unit/a.py"),
        ("test-bash", "uv run ruff check --fix --preview tests/unit/a.py"),
        ("test-bash", "uv run ruff check --fix --select ALL tests/unit/a.py"),
        ("test-bash", "uv run ruff check --fix --output-format=concise tests/unit/a.py"),
        ("test-bash", "uv run ruff check --fix --config fix=true tests/unit/a.py"),
        ("test-bash", "uv run ruff check --fix --add-noqa tests/unit/a.py"),
        ("test-bash", "uv run ruff format --preview tests/unit/a.py"),
        ("test-bash", "uv run ruff format --config tests/ruff.toml tests/unit/a.py"),
        ("test-bash", "uv run ruff format --output-file tests/out.txt tests/unit/a.py"),
        ("code-bash", "uv run ruff check --fix"),
        ("code-bash", "uv run ruff format"),
        ("code-bash", "uv run ruff format src/tq/a.py tests/unit/a.py"),
        ("code-bash", "uv run ruff check --fix src/tq"),
        ("code-bash", "uv run ruff format scripts"),
        ("code-bash", "uv run ruff format src"),
        ("code-bash", "uv run ruff check --fix scripts/guard_shell.py"),
        ("code-bash", "uv run ruff format scripts/claude_guard.py"),
        ("code-bash", "uv run ruff format src/tq/a.py scripts/run_gates.py"),
        ("code-bash", "uv run ruff format scripts/json.pyc"),
        ("code-bash", "uv run ruff check --fix src/tq/*.py"),
        ("code-bash", "uv run ruff format scripts/qa_?.py"),
    ],
)
def test_ruffs_writing_forms_are_denied_without_a_path_in_the_lane_or_with_other_options(
    mode: str, command: str
) -> None:
    decision = decide(mode, bash(command), PROJECT)
    assert decision.kind == "deny", command
    assert "gates" in decision.reason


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


# --- D5: any extension counts for a standard-library name in scripts/ --------------------


@pytest.mark.parametrize(
    "name",
    ["json.pyc", "json.cpython-311-x86_64-linux-gnu.so", "json"],
)
def test_a_stdlib_name_with_any_extension_in_scripts_is_refused(name: str) -> None:
    # Boundary guard; the mutation first.split(".", 1)[0] -> first.removesuffix(".py") fails it.
    target = PROJECT / "scripts" / name
    assert shadows_standard_library(target, PROJECT)
    assert kind("ops-write", write(str(target))) == "deny", name
    assert kind("ops-bash", bash(f"rm scripts/{name}")) == "deny", name
    assert kind("ops-bash", bash(f"git mv scripts/a.py scripts/{name}")) == "deny", name


@pytest.mark.parametrize("name", ["jsonx.pyc", "toolx.cpython-311-x86_64-linux-gnu.so"])
def test_a_name_that_is_not_a_stdlib_stem_is_not_a_shadow(name: str) -> None:
    assert not shadows_standard_library(PROJECT / "scripts" / name, PROJECT)
    assert kind("ops-write", write(str(PROJECT / "scripts" / name))) == "allow", name


# --- ADR-39 rule 2: the team core's folder is a second import root -------------------------


def test_the_move_guard_knows_the_two_roots() -> None:
    assert guard_moves.SCRIPTS_ROOT == "scripts"
    assert guard_moves.CORE_ROOT == "scripts/team"


@pytest.mark.parametrize(
    "name", ["hashlib.py", "json", "json.pyc", "json.cpython-311-x86_64-linux-gnu.so"]
)
def test_a_stdlib_name_at_the_top_of_the_core_folder_is_refused(name: str) -> None:
    target = PROJECT / "scripts" / "team" / name
    assert shadows_standard_library(target, PROJECT)
    assert kind("ops-write", write(str(target))) == "deny", name
    assert kind("ops-bash", bash(f"rm scripts/team/{name}")) == "deny", name
    assert kind("ops-bash", bash(f"git mv scripts/a.py scripts/team/{name}")) == "deny", name


@pytest.mark.parametrize("name", ["team_lib/hashlib.py", "jsonx.py", "toolx.pyc"])
def test_a_name_that_is_not_a_top_level_stdlib_stem_is_writable_in_the_core_folder(
    name: str,
) -> None:
    target = PROJECT / "scripts" / "team" / name
    assert not shadows_standard_library(target, PROJECT)
    assert kind("ops-write", write(str(target))) == "allow", name


@pytest.mark.parametrize(
    ("name", "refused"),
    [
        ("agent.py", False),  # the existing core module itself
        ("agent/x.py", True),  # a package would replace the core module agent.py
        ("agent.pyc", True),
        ("tool.py", True),  # the flat names collide with scripts/tool.py (rule 2)
        ("tool/x.py", True),
        ("tool.cpython-311-x86_64-linux-gnu.so", True),
        ("fresh.py", False),
        ("team_lib/agent.py", False),  # deeper than the first part
    ],
)
def test_a_core_target_with_the_stem_of_a_module_of_either_root_is_refused(
    tmp_path: Path, name: str, refused: bool
) -> None:
    (tmp_path / "scripts" / "team" / "team_lib").mkdir(parents=True)
    (tmp_path / "scripts" / "team" / "agent.py").write_text("")
    (tmp_path / "scripts" / "tool.py").write_text("")
    target = tmp_path / "scripts" / "team" / name
    assert shadows_a_script(target, tmp_path) is refused


@pytest.mark.parametrize(
    ("package", "name", "refused"),
    [
        ("scripts/team/team_lib", "scripts/team/team_lib.py", True),
        ("scripts/qa_lib", "scripts/team/qa_lib/x.py", True),
        ("scripts/qa_lib", "scripts/qa_lib.py", True),
        ("scripts/team/team_lib", "scripts/team_lib/x.py", True),
        ("scripts/team/team_lib", "scripts/team/team_lib/x.py", False),
        ("scripts/qa_lib", "scripts/qa_lib/x.py", False),
    ],
)
def test_a_target_with_the_stem_of_a_package_folder_of_either_root_is_refused(
    tmp_path: Path, package: str, name: str, refused: bool
) -> None:
    """A package folder at the top of either root shadows a module or package of the same stem
    (ADR-39 rule 2)."""
    (tmp_path / package).mkdir(parents=True)
    assert shadows_a_script(tmp_path / name, tmp_path) is refused
