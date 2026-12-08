"""The project settings name the notifier's hook, activity file and deny rule (D7)."""

import json
import os
import shlex
import subprocess
from pathlib import Path
from typing import Any

import pytest

from notify_lib.settings import config_path, state_folder
from support.team_files import ROOT

SETTINGS = ROOT / ".claude" / "settings.json"


def settings() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(SETTINGS.read_text(encoding="utf-8"))
    return loaded


def commands(event: str) -> list[str]:
    groups = settings().get("hooks", {}).get(event, [])
    return [hook["command"] for group in groups for hook in group["hooks"]]


def script_words(command: str) -> list[str]:
    """The words of a hook command that name a Python script, ``$CLAUDE_PROJECT_DIR`` kept."""
    return [w for w in shlex.split(command) if w.endswith(".py")]


def missing_scripts(command: str, repository: Path) -> list[str]:
    """The scripts a hook command names that are not files (FT-G, the variable is the repo)."""
    named = [w.replace("$CLAUDE_PROJECT_DIR", str(repository)) for w in script_words(command)]
    return [w for w in named if not (repository / w).is_file()]


def all_commands() -> list[str]:
    return [c for event in settings().get("hooks", {}) for c in commands(event)]


def test_every_script_a_hook_command_names_exists() -> None:
    # FT-G: a missed path would stop the notices without an error.
    named = [w for c in all_commands() for w in script_words(c)]
    assert named, "no hook command names a script"
    assert [c for c in all_commands() if missing_scripts(c, ROOT)] == []


def test_a_sample_hook_naming_a_missing_script_is_found(tmp_path: Path) -> None:
    (tmp_path / "scripts" / "team").mkdir(parents=True)
    (tmp_path / "scripts" / "team" / "notify.py").write_text("")
    good = 'uv run python "$CLAUDE_PROJECT_DIR/scripts/team/notify.py" hook'
    old = 'uv run python "$CLAUDE_PROJECT_DIR/scripts/notify.py" hook'
    assert missing_scripts(good, tmp_path) == []
    assert missing_scripts(old, tmp_path) == [f"{tmp_path}/scripts/notify.py"]


def test_the_notification_hook_runs_the_notifier_hook_command() -> None:
    (command,) = commands("Notification")
    assert "$CLAUDE_PROJECT_DIR/scripts/team/notify.py" in command
    assert command.endswith(" hook")


def activity_command() -> str:
    """The PostToolUse hook with no matcher: the activity marker (the phase guard's has one)."""
    groups = settings()["hooks"]["PostToolUse"]
    (command,) = [h["command"] for g in groups if "matcher" not in g for h in g["hooks"]]
    return str(command)


def test_the_post_tool_use_hook_touches_the_activity_file_in_the_state_folder() -> None:
    command = activity_command()
    default_state = state_folder({}, Path("$HOME"))
    assert str(default_state) in command
    assert "XDG_STATE_HOME" in command
    assert "touch" in command
    assert f"{default_state.name}" in command
    assert "/activity" in command


@pytest.mark.parametrize("branch", ["absolute", "unset"])
def test_the_activity_hook_command_creates_the_activity_file_in_both_branches(
    tmp_path: Path, branch: str
) -> None:
    command = activity_command()
    home = tmp_path / "home"
    home.mkdir()
    environ = {"PATH": os.environ["PATH"], "HOME": str(home)}
    if branch == "absolute":
        environ["XDG_STATE_HOME"] = str(tmp_path / "state")
    done = subprocess.run(["sh", "-c", command], env=environ, capture_output=True, text=True)
    assert (done.returncode, done.stderr) == (0, "")
    assert (state_folder(environ, home) / "activity").is_file()


def test_the_notification_hook_has_a_timeout_of_90_seconds() -> None:
    groups = settings()["hooks"]["Notification"]
    assert [hook["timeout"] for group in groups for hook in group["hooks"]] == [90]


def test_the_deny_rules_cover_read_and_edit_of_the_secret_file() -> None:
    secret = config_path({}, Path("~"))
    deny = settings().get("permissions", {}).get("deny", [])
    assert f"Read({secret})" in deny
    assert f"Edit({secret})" in deny
