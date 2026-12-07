"""Hand-built Lead transcript lines, shared by the Lead measures and phases tests.

Assistant lines carry ``tool_use`` and ``text`` blocks, user lines are typed as a string or
carry a ``tool_result`` list, and task notifications contain
``<tool-use-id>ID</tool-use-id>``. Times are seconds after a fixed UTC start.
"""

from datetime import UTC, datetime, timedelta

START = datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC)

Line = dict[str, object]


def ts(sec: float, base: datetime = START) -> str:
    return (base + timedelta(seconds=sec)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def use(call_id: str, name: str, **tool_input: object) -> dict[str, object]:
    return {"type": "tool_use", "id": call_id, "name": name, "input": tool_input}


def asst(sec: float, *blocks: dict[str, object], base: datetime = START) -> Line:
    return {
        "type": "assistant",
        "timestamp": ts(sec, base),
        "message": {"role": "assistant", "content": list(blocks)},
    }


def said(sec: float) -> Line:
    return asst(sec, {"type": "text", "text": "words"})


def typed(sec: float) -> Line:
    return {
        "type": "user",
        "timestamp": ts(sec),
        "message": {"role": "user", "content": "a message from the user"},
    }


def result(sec: float, call_id: str, text: str) -> Line:
    block = {"type": "tool_result", "tool_use_id": call_id, "content": text}
    return {
        "type": "user",
        "timestamp": ts(sec),
        "message": {"role": "user", "content": [block]},
    }


def notified(sec: float, call_id: str) -> Line:
    return {
        "type": "queue-operation",
        "timestamp": ts(sec),
        "content": f"<task-notification><tool-use-id>{call_id}</tool-use-id></task-notification>",
    }


def agent_start(sec: float, call_id: str = "A1") -> list[Line]:
    return [asst(sec, use(call_id, "Agent", prompt="x")), result(sec + 1, call_id, "agentId: ag1")]


def bash_start(sec: float, command: str, call_id: str = "B1", task: str = "bt1") -> list[Line]:
    call = use(call_id, "Bash", command=command, run_in_background=True)
    return [asst(sec, call), result(sec + 1, call_id, f"started with ID: {task}")]
