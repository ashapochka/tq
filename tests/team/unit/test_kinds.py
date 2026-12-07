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
    ],
)
def test_kind_of_names_each_kind_with_the_profiles_names(command: str, kind: str) -> None:
    assert kinds.kind_of(command, kinds.kind_rules(NAMES)) == kind


@pytest.mark.parametrize(
    "command",
    [
        "grep -n check_all.py README.md",
        "cat scripts/wf.py",
        "echo scripts/team/costs.py",
        "uv run python scripts/gates.py",
        "uv run python scripts/tasks.py fixes add-x",
        "ls",
    ],
)
def test_kind_of_a_command_that_only_mentions_a_script_or_names_another_has_none(
    command: str,
) -> None:
    assert kinds.kind_of(command, kinds.kind_rules(NAMES)) is None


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
