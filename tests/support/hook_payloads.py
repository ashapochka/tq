"""Tool-call payloads as the Claude hooks receive them, for the guard tests."""

from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]


def bash(command: str) -> dict[str, object]:
    """The payload of a Bash tool call."""
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def write(file_path: str, tool: str = "Write") -> dict[str, object]:
    """The payload of a file-writing tool call."""
    return {"tool_name": tool, "tool_input": {"file_path": file_path}}
