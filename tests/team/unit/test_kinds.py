"""Tests of the command kinds read from the profile (D6): names, rules and missing labels."""

import pytest

from team_lib import kinds

PROFILE = """\
# Profile

## Scripts

- gate command: `uv run python scripts/check_all.py` runs the gates; also `scripts/other.py`.
- QA runner: `scripts/qa/probe.py`
- review diff: `scripts/show_diff.py`
- workflow tasks: `scripts/wf.py`
- agent costs and work: `scripts/team/costs.py`
- notes: `scripts/unrelated.py`

## Other

- gate command: `scripts/outside.py`
"""

NAMES = {
    "gate command": "check_all.py",
    "QA runner": "probe.py",
    "review diff": "show_diff.py",
    "workflow tasks": "wf.py",
    "agent costs and work": "costs.py",
}

ORDER = [
    "fixes", "gates", "qa pack", "qa pass", "red check", "review diff", "cost report",
    "targeted tests", "openspec", "install", "commit",
]  # fmt: skip


def kind_of(command: str) -> str | None:
    return kinds.kind_of(command, kinds.kind_rules(NAMES))


def test_the_labels_and_the_kinds_they_serve() -> None:
    assert kinds.SCRIPT_LABELS == {
        "workflow tasks": (
            "fixes", "gates", "qa pack", "qa pass", "red check", "review diff", "cost report",
        ),
        "gate command": ("gates",),
        "QA runner": ("qa pass",),
        "review diff": ("review diff",),
        "agent costs and work": ("cost report",),
    }  # fmt: skip


def test_the_labels_come_in_the_order_the_rules_first_name_them() -> None:
    assert list(kinds.SCRIPT_LABELS) == [
        "workflow tasks", "gate command", "QA runner", "review diff", "agent costs and work",
    ]  # fmt: skip


def test_script_names_takes_the_first_script_of_each_labelled_line() -> None:
    assert kinds.script_names(PROFILE) == NAMES


def test_script_names_leaves_out_a_label_without_line_or_script() -> None:
    text = "## Scripts\n\n- gate command: no script here\n- QA runner: `scripts/q.py`\n"
    assert kinds.script_names(text) == {"QA runner": "q.py"}


def test_script_names_ignores_a_line_outside_the_scripts_section() -> None:
    assert kinds.script_names("## Other\n\n- gate command: `scripts/g.py`\n") == {}


def test_missing_labels_come_in_rule_order() -> None:
    assert kinds.missing_labels(NAMES) == []
    assert kinds.missing_labels({"review diff": "x.py", "gate command": "g.py"}) == [
        "workflow tasks",
        "QA runner",
        "agent costs and work",
    ]
    assert kinds.missing_labels({}) == list(kinds.SCRIPT_LABELS)


def test_the_rules_come_in_the_order_of_the_kinds() -> None:
    assert [kind for kind, _ in kinds.kind_rules(NAMES)] == ORDER


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("uv run python scripts/wf.py fixes add-x", "fixes"),
        ("uv run python scripts/check_all.py", "gates"),
        ("uv run python scripts/wf.py green add-x", "gates"),
        ("uv run python scripts/wf.py qa-start D --change add-x", "qa pass"),
        ("uv run python scripts/wf.py qa-end D --since HEAD", "qa pack"),
        ("uv run python scripts/qa/probe.py all", "qa pass"),
        ("cd /p && uv run python scripts/wf.py qa-end D", "qa pack"),
        ("uv run python scripts/wf.py red add-x @ids", "red check"),
        ("uv run python scripts/wf.py verify add-x", "review diff"),
        ("uv run python scripts/show_diff.py add-x", "review diff"),
        ("uv run python scripts/wf.py report add-x", "cost report"),
        ("uv run python scripts/team/costs.py harvest", "cost report"),
        ("uv run pytest tests/unit -q", "targeted tests"),
        ("openspec validate --all --strict", "openspec"),
        ("uv tool install .", "install"),
        ("git commit -m 'a message'", "commit"),
        ("rtk bypass uv run python scripts/wf.py qa-end D --since HEAD", "qa pack"),
        ("rtk uv run python scripts/check_all.py", "gates"),
        ("rtk git commit -m x", "commit"),
        ("python3 /repo/scripts/check_all.py", "gates"),
        pytest.param(
            "uv run python scripts/qa/probe.py --check-defects", "qa pass", id="probe-without-all"
        ),
        pytest.param(
            "git commit -m 'run check_all.py first'", "commit", id="commit-message-names-script"
        ),
    ],
)
def test_kind_of_names_each_kind_with_the_profiles_names(command: str, kind: str) -> None:
    assert kind_of(command) == kind


@pytest.mark.parametrize(
    "command",
    [
        pytest.param("grep -n check_all.py README.md", id="grep-script"),
        pytest.param("cat scripts/wf.py", id="cat-script"),
        pytest.param("echo scripts/team/costs.py", id="echo-script"),
        pytest.param("uv run python scripts/gates.py", id="another-gate-script"),
        pytest.param("uv run python scripts/tasks.py fixes add-x", id="another-task-script"),
        pytest.param("uv run rtk rtk pytest tests/x.py", id="uv-run-second-rtk"),
        pytest.param("ls", id="plain-ls"),
        pytest.param("qa-start add-x", id="task-word-alone"),
        pytest.param(
            "uv run python scripts/notify.py send --text 'wf.py fixes ran'", id="script-in-text"
        ),
        pytest.param("echo uv tool install", id="echo-install"),
        pytest.param("cat openspec/changes/x/tasks.md", id="cat-openspec-path"),
        pytest.param("grep -n openspec CLAUDE.md", id="grep-openspec"),
        pytest.param("grep -n pytest pyproject.toml", id="grep-pytest"),
        pytest.param("uv run python scripts/x.py --pytest", id="pytest-as-option"),
        pytest.param("git status", id="other-git-command"),
        pytest.param("", id="empty-command"),
    ],
)
def test_kind_of_a_command_that_only_mentions_a_script_or_names_another_has_none(
    command: str,
) -> None:
    assert kind_of(command) is None


def test_simple_commands_drops_a_wrapped_rtk_but_keeps_the_uv_run_before_it() -> None:
    assert kinds._simple_commands("X=1 uv run rtk bypass pytest a | tail") == [
        "uv run pytest a",
        "tail",
    ]


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        pytest.param(
            "rtk bypass uv run pytest tests/unit/x.py -q", "targeted tests", id="rtk-bypass-pytest"
        ),
        pytest.param("rtk openspec validate --all --strict", "openspec", id="rtk-openspec"),
        pytest.param(
            "rtk bypass uv tool install --reinstall .", "install", id="rtk-bypass-install"
        ),
        pytest.param(
            "uv run rtk pytest tests/unit/x.py -q", "targeted tests", id="uv-run-rtk-pytest"
        ),
        pytest.param(
            "uv run rtk bypass pytest tests/unit/x.py -q",
            "targeted tests",
            id="uv-run-rtk-bypass-pytest",
        ),
        pytest.param("uv run rtk python scripts/check_all.py", "gates", id="uv-run-rtk-gates"),
        pytest.param(
            "uv run rtk bypass python scripts/wf.py qa-end D --since HEAD",
            "qa pack",
            id="uv-run-rtk-bypass-qa-pack",
        ),
        pytest.param("S=1 git commit -m m", "commit", id="assignment-before-commit"),
        pytest.param("cd /p && git commit -m x", "commit", id="commit-after-and"),
        pytest.param(
            ".venv/bin/python scripts/wf.py fixes S OUT", "fixes", id="venv-python-script"
        ),
    ],
)
def test_kind_of_reads_a_wrapper_an_assignment_or_a_runner_in_front(
    command: str, kind: str
) -> None:
    assert kind_of(command) == kind


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        pytest.param(
            "uv run pytest && python scripts/wf.py fixes c", "fixes", id="script-before-pytest"
        ),
        pytest.param("uv run pytest; openspec list", "targeted tests", id="pytest-before-openspec"),
    ],
)
def test_kind_of_takes_the_first_rule_that_matches(command: str, kind: str) -> None:
    assert kind_of(command) == kind


@pytest.mark.parametrize(
    "command",
    [
        pytest.param("ls x; openspec validate y", id="after-semicolon"),
        pytest.param("cd /p && openspec archive z", id="after-and"),
        pytest.param("S=1 openspec list", id="after-assignment"),
    ],
)
def test_kind_of_openspec_matches_a_simple_command_that_starts_with_it(command: str) -> None:
    assert kind_of(command) == "openspec"


@pytest.mark.parametrize(
    "command",
    [
        pytest.param("pytest -q", id="bare-pytest"),
        pytest.param("uv run python -m pytest x", id="uv-python-m-pytest"),
        pytest.param(".venv/bin/python -m pytest x", id="venv-python-m-pytest"),
        pytest.param("ls && uv run pytest y | tail -3", id="pytest-after-and"),
    ],
)
def test_kind_of_targeted_tests_matches_a_simple_command_that_runs_pytest(command: str) -> None:
    assert kind_of(command) == "targeted tests"


def test_a_kind_whose_scripts_are_all_missing_has_no_rule() -> None:
    rules = kinds.kind_rules({"gate command": "check_all.py"})
    assert [kind for kind, _ in rules] == ["gates", *ORDER[7:]]
    assert kinds.kind_of("uv run python scripts/check_all.py", rules) == "gates"
    assert kinds.kind_of("uv run python scripts/wf.py green x", rules) is None
    assert kinds.kind_of("uv run python scripts/wf.py qa-end D", rules) is None


def test_a_kind_keeps_its_other_script_when_one_is_missing() -> None:
    rules = kinds.kind_rules({"workflow tasks": "wf.py"})
    assert kinds.kind_of("uv run python scripts/wf.py green x", rules) == "gates"
    assert kinds.kind_of("uv run python scripts/check_all.py", rules) is None


def test_no_names_leave_only_the_tool_rules() -> None:
    rules = kinds.kind_rules({})
    assert [kind for kind, _ in rules] == ORDER[7:]
    assert kinds.kind_of("uv run pytest x", rules) == "targeted tests"
