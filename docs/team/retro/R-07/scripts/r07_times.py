# ruff: noqa: D103, C901 -- R-07's one-off analysis scripts, kept as the record of how its charts were made; B-114 rebuilds them as notebooks
"""R-07 time analysis, part 1: where the team's wall time goes, from the session transcripts.

Usage: python r07_times.py SINCE_ISO_DATE OUT_DIR
Writes OUT_DIR/agent_runs.csv (one row per subagent run: session, change, role, start, end,
minutes) and OUT_DIR/lead_tools.csv (one row per Lead foreground tool call: session, change
at that time, kind, description, start, seconds). Background Bash calls (timers, long runs
started in the background) are listed with their start only; their length comes from the
task notification, which the transcript records as a user message.
"""

import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

PROJECT = Path.home() / ".claude/projects/-home-asher-prj-openspectest"
since, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)


def ts(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def kind_of(command: str, description: str) -> str:
    c = command
    if "run_gates.py" in c or "flow.py green" in c:
        return "gates"
    if "flow.py fixes" in c:
        return "gates+qa (fixes)"
    if "qa-start" in c or "qa-end" in c or "qa_run.py" in c:
        return "qa scripted pass"
    if "mutate.sh" in c:
        return "mutation"
    if "flow.py red" in c:
        return "red check"
    if "flow.py report" in c or "agent_costs.py" in c:
        return "cost report"
    if "flow.py verify" in c or "review_diff.py" in c:
        return "review diff"
    if re.search(r"\bpytest\b", c):
        return "targeted tests"
    if "openspec" in c:
        return "openspec"
    if "startup.py" in c or "uv tool install" in c:
        return "measurement"
    if c.strip().startswith("sleep"):
        return "timer"
    if "git commit" in c or "git add" in c:
        return "commit"
    return "other shell"


runs = []
tools = []
for session in sorted(PROJECT.glob("*.jsonl")):
    sid = session.stem
    lines = [json.loads(line) for line in session.open()]
    stamped = [d for d in lines if d.get("timestamp")]
    if not stamped or stamped[-1]["timestamp"][:10] < since:
        continue
    # Lead tool calls: pair tool_use with its tool_result.
    pending: dict[str, tuple[str, str, str, bool]] = {}
    change = "-"
    for d in stamped:
        msg = d.get("message") or {}
        content = msg.get("content")
        if d.get("type") == "assistant" and isinstance(content, list):
            for c in content:
                if c.get("type") != "tool_use":
                    continue
                inp = c.get("input", {})
                desc = inp.get("description", "") or ""
                m = re.match(r"\[([a-z0-9-]+)\]", desc)
                if m and m.group(1) != "adhoc":
                    change = m.group(1)
                if c["name"] == "Bash":
                    bg = bool(inp.get("run_in_background"))
                    pending[c["id"]] = (
                        d["timestamp"],
                        kind_of(inp.get("command", ""), desc),
                        desc,
                        bg,
                    )
                elif c["name"] in ("Agent", "Edit", "Write", "Read", "AskUserQuestion", "Skill"):
                    pending[c["id"]] = (
                        d["timestamp"],
                        c["name"].lower(),
                        desc,
                        c["name"] == "Agent",
                    )
        if d.get("type") == "user" and isinstance(content, list):
            for c in content:
                if c.get("type") == "tool_result" and c.get("tool_use_id") in pending:
                    start, kind, desc, bg = pending.pop(c["tool_use_id"])
                    secs = 0.0 if bg else (ts(d["timestamp"]) - ts(start)).total_seconds()
                    tools.append(
                        [
                            sid,
                            change,
                            kind,
                            desc,
                            start,
                            round(secs, 1),
                            "background" if bg else "foreground",
                        ]
                    )
    # Subagent runs.
    for meta in sorted((PROJECT / sid / "subagents").glob("*.meta.json")):
        info = json.loads(meta.read_text())
        transcript = meta.with_name(meta.name.replace(".meta.json", ".jsonl"))
        if not transcript.exists():
            continue
        stamps = [json.loads(line).get("timestamp") for line in transcript.open()]
        stamps = [s for s in stamps if s]
        if not stamps:
            continue
        desc = info.get("description", "")
        m = re.match(r"\[([a-z0-9-]+)\]\s*(.*)", desc)
        runs.append(
            [
                sid,
                m.group(1) if m else "-",
                info.get("agentType", ""),
                desc,
                stamps[0],
                stamps[-1],
                round((ts(stamps[-1]) - ts(stamps[0])).total_seconds() / 60, 2),
                info.get("model", ""),
            ]
        )

with (out / "agent_runs.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["session", "change", "role", "description", "start", "end", "minutes", "model"])
    w.writerows(runs)
with (out / "lead_tools.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["session", "change", "kind", "description", "start", "seconds", "mode"])
    w.writerows(tools)
print(len(runs), "agent runs;", len(tools), "Lead tool calls")
