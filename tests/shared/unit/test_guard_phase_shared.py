"""ADR-42 fitness tests (a) and (b): they read the guard, the skill folder and the settings."""

import json

import guard_phase_steps
from support.team_files import LIFECYCLE, ROOT, phase_file_names


def test_adr_42_a_the_phases_keys_are_the_files_the_core_names() -> None:
    core = (LIFECYCLE / "SKILL.md").read_text(encoding="utf-8")
    assert sorted(guard_phase_steps.PHASES) == sorted(phase_file_names(core))
    assert guard_phase_steps.PHASES["build.md"] == "2. BUILD"


def test_adr_42_b_settings_hold_the_four_hooks_with_their_matchers() -> None:
    hooks = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
    expected = {
        "UserPromptSubmit": (None, "prompt"),
        "PostToolUse": ("Read|Bash|Write|Edit", "record"),
        "SessionStart": ("compact|resume", "reset"),
        "PreToolUse": ("Bash|Agent|Task|Write|Edit", "check"),
    }
    for event, (matcher, mode) in expected.items():
        found = [
            (group.get("matcher"), hook["command"])
            for group in hooks[event]
            for hook in group["hooks"]
            if "guard_phase.py" in hook["command"]
        ]
        assert [(m, c.rsplit(" ", 1)[-1]) for m, c in found] == [(matcher, mode)], event
