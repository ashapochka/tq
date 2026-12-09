"""Synthetic Claude Code transcripts for the tests of the team scripts.

The records are shaped like the real ones (an ``assistant`` line with
``message.id``, ``message.model``, ``message.usage``, ``effort`` and
``timestamp``) with invented numbers.
"""

import json
from pathlib import Path

from team_lib import transcripts
from team_support.lead_lines import use

REPO = Path("/work/my_repo")
PRICES = {
    "source": "test",
    "as_of": "2026-11-26",
    "models": {
        "big": {
            "input": 4,
            "output": 20,
            "cache_read": 0.2,
            "cache_write_5m": 5,
            "cache_write_1h": 8,
        },
        "small": {
            "input": 1,
            "output": 2,
            "cache_read": 0.1,
            "cache_write_5m": 1,
            "cache_write_1h": 2,
            "long_prompt": {
                "threshold": 100_000,
                "input": 10,
                "output": 20,
                "cache_read": 1,
                "cache_write_5m": 10,
                "cache_write_1h": 20,
            },
        },
    },
}


def response(
    msg_id: str,
    model: str = "big",
    effort: str = "high",
    *,
    inp: int = 0,
    out: int = 0,
    read: int = 0,
    w5: int = 0,
    w1: int = 0,
    web: int = 0,
    day: str = "2026-11-25",
) -> dict[str, object]:
    """One assistant record as Claude Code writes it."""
    return {
        "type": "assistant",
        "timestamp": f"{day}T10:00:00.000Z",
        "effort": effort,
        "message": {
            "id": msg_id,
            "model": model,
            "usage": {
                "input_tokens": inp,
                "output_tokens": out,
                "cache_read_input_tokens": read,
                "cache_creation_input_tokens": w5 + w1,
                "cache_creation": {
                    "ephemeral_5m_input_tokens": w5,
                    "ephemeral_1h_input_tokens": w1,
                },
                "server_tool_use": {"web_search_requests": web},
            },
        },
    }


def write_jsonl(path: Path, records: list[object], extra_lines: tuple[str, ...] = ()) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r) for r in records] + list(extra_lines)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def project(home: Path) -> Path:
    return transcripts.project_dir(REPO, home)


def add_subagent(
    home: Path, session: str, agent_id: str, meta: dict[str, object], records: list[object]
) -> None:
    folder = project(home) / session / "subagents"
    write_jsonl(folder / f"agent-{agent_id}.jsonl", records)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"agent-{agent_id}.meta.json").write_text(json.dumps(meta), encoding="utf-8")


def add_session(home: Path, session: str, records: list[object]) -> None:
    write_jsonl(project(home) / f"{session}.jsonl", records)


AGENT_SETTING = {"type": "agent-setting", "agentSetting": "test-engineer"}


def add_workflow_agent(home: Path, session: str, run: str, agent_id: str) -> Path:
    """A workflow agent transcript: ``<session>/subagents/workflows/<run>/agent-<id>.jsonl``."""
    path = project(home) / session / "subagents" / "workflows" / run / f"agent-{agent_id}.jsonl"
    write_jsonl(path, [response(f"w-{agent_id}", inp=1)])
    return path


def add_headless(home: Path, session: str) -> None:
    """A top-level session that holds an ``agent-setting`` line."""
    add_session(home, session, [AGENT_SETTING, response(f"h-{session}", inp=1)])


def prices_file(tmp_path: Path) -> Path:
    path = tmp_path / "prices.json"
    path.write_text(json.dumps(PRICES), encoding="utf-8")
    return path


def with_block(msg_id: str, block: object) -> dict[str, object]:
    """An assistant record that carries one content block, as Claude Code writes them."""
    record = response(msg_id, out=1)
    record["message"]["content"] = [block]
    return record


def priced_call(
    msg_id: str, description: str, tokens: int, model: str = "big"
) -> dict[str, object]:
    """One priced Lead response holding one Agent call described as ``description``."""
    line = response(msg_id, model, inp=tokens)
    message = line["message"]
    assert isinstance(message, dict)
    message["content"] = [use(f"c-{msg_id}", "Agent", description=description, prompt="x")]
    return line


def stamp(day: str, clock: str) -> str:
    """A transcript timestamp: UTC, milliseconds, a ``Z``."""
    return f"{day}T{clock}.000Z"


def bash_call(
    call_id: str,
    timestamp: str,
    command: str,
    description: str = "",
    *,
    background: bool = False,
) -> dict[str, object]:
    """A Lead assistant record that starts one Bash call."""
    tool_input: dict[str, object] = {"command": command, "description": description}
    if background:
        tool_input["run_in_background"] = True
    block = {"type": "tool_use", "id": call_id, "name": "Bash", "input": tool_input}
    return {"type": "assistant", "timestamp": timestamp, "message": {"content": [block]}}


def call_result(call_id: str, timestamp: str) -> dict[str, object]:
    """The user record that answers a call."""
    block = {"type": "tool_result", "tool_use_id": call_id, "content": "ok"}
    return {"type": "user", "timestamp": timestamp, "message": {"content": [block]}}


def notification(call_id: str, timestamp: str) -> dict[str, object]:
    """The user record that tells a background call has ended."""
    return {
        "type": "user",
        "timestamp": timestamp,
        "message": {"content": notification_text(call_id)},
    }


def notification_text(call_id: str) -> str:
    return f"<task-notification>\n<tool-use-id>{call_id}</tool-use-id>\n</task-notification>"


def queued_notification(call_id: str, timestamp: str) -> dict[str, object]:
    """The ``queue-operation`` record that holds a task notification."""
    return {
        "type": "queue-operation",
        "operation": "enqueue",
        "timestamp": timestamp,
        "content": notification_text(call_id),
    }


def attached_notification(call_id: str, timestamp: str) -> dict[str, object]:
    """The ``attachment`` record (``queued_command``) that holds a task notification."""
    return {
        "type": "attachment",
        "timestamp": timestamp,
        "attachment": {"type": "queued_command", "prompt": notification_text(call_id)},
    }


def text_block(text: str) -> dict[str, object]:
    return {"type": "text", "text": text}


def tool_block(name: str, **tool_input: object) -> dict[str, object]:
    return {"type": "tool_use", "name": name, "input": tool_input}
