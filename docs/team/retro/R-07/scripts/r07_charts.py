# ruff: noqa: E501, D103 -- R-07's one-off analysis scripts, kept as the record of how its charts were made; B-114 rebuilds them as notebooks
"""R-07: build the SVG charts and a JSON summary from the collected timing data.

Usage: python r07_charts.py DATA_DIR OUT_DIR
"""

import collections
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svgbars import bar_chart

data, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
summary: dict[str, object] = {}
CHANGES = [
    "polish-cli-wording",
    "reschedule-and-duplicate",
    "close-spec-gaps",
    "check-hook-startup",
    "polish-task-id-form",
    "split-due-expressions",
]
G1_G2 = {
    "polish-cli-wording": 96,
    "reschedule-and-duplicate": 90,
    "close-spec-gaps": 75,
    "check-hook-startup": 10,
    "polish-task-id-form": 60,
    "split-due-expressions": 72,
}
ROLES = [
    "spec-reviewer",
    "test-engineer",
    "software-engineer",
    "code-reviewer",
    "solution-architect",
    "ux-reviewer",
    "prompt-auditor",
    "qa-engineer",
]

# 1. Agent wall time by role.
runs = [
    r
    for r in csv.DictReader((data / "agent_runs.csv").open())
    if r["start"][:10] >= "2026-12-01" and r["change"] in CHANGES
]
by_role = collections.defaultdict(list)
for r in runs:
    by_role[r["role"]].append(float(r["minutes"]))
rows = sorted(((k, sum(v)) for k, v in by_role.items()), key=lambda kv: -kv[1])
bar_chart(
    out / "01-agent-time-by-role.svg",
    "Agent wall time by role, R-07 window (6 changes)",
    rows,
    "min",
    note="Sum of each run's first-to-last transcript timestamp; runs overlap in time.",
)
summary["agent_minutes_by_role"] = {
    k: [
        len(by_role[k]),
        round(v, 1),
        round(sorted(by_role[k])[len(by_role[k]) // 2], 1),
        round(max(by_role[k]), 1),
    ]
    for k, v in rows
}

# 2. Per change: agent minutes by role (stacked), against G1-to-G2 wall time.
per = collections.defaultdict(lambda: collections.defaultdict(float))
for r in runs:
    per[r["change"]][r["role"]] += float(r["minutes"])
stacks = [(f"{c} ({G1_G2[c]} min G1-G2)", [per[c][role] for role in ROLES]) for c in CHANGES]
bar_chart(
    out / "02-agent-time-per-change.svg",
    "Agent minutes per change, by role",
    [],
    "min",
    note="Label: the change's G1-to-G2 wall time. The QA engineer's share is the largest in 5 of 6.",
    stacks=stacks,
    legend=ROLES,
)

# 3. Where the G1-to-G2 time goes (window totals, activities overlap).
measured = list(csv.DictReader((data / "runs_measured.csv").open()))
qa_pass = sum(float(r["seconds"]) for r in measured if r["what"] == "qa scripted pass") / 60
gate_py = sum(float(r["seconds"]) for r in measured if r["what"] == "pytest --cov") / 60
groups = {
    "QA engineer runs": sum(by_role["qa-engineer"]),
    "QA scripted passes (runner)": qa_pass,
    "makers (test + software engineer)": sum(by_role["test-engineer"])
    + sum(by_role["software-engineer"]),
    "reviewers (spec, code, arch, UX, prompt)": sum(
        sum(by_role[k])
        for k in (
            "spec-reviewer",
            "code-reviewer",
            "solution-architect",
            "ux-reviewer",
            "prompt-auditor",
        )
    ),
    "gate pytest runs": gate_py,
}
rows = sorted(groups.items(), key=lambda kv: -kv[1])
bar_chart(
    out / "03-where-change-time-goes.svg",
    f"Where the time goes: {sum(G1_G2.values())} min of G1-to-G2 over 6 changes",
    rows,
    "min",
    note="Agent runs from transcripts; QA passes and gate runs from their own timing lines.",
)
summary["activities_minutes"] = {k: round(v, 1) for k, v in rows}

# 4-6. Tests: layer, area, outliers (one serial run, --durations=0).
dur = []
for line in (data / "durations.txt").open():
    m = re.match(r"^\s*(\d+\.\d+)s (call|setup|teardown)\s+(\S+)", line)
    if m:
        dur.append((float(m.group(1)), m.group(2), m.group(3)))
per_test = collections.defaultdict(float)
for secs, _, test in dur:
    per_test[test] += secs


def layer(t: str) -> str:
    return t.split("/")[1] if t.startswith("tests/") else "other"


def area(t: str) -> str:
    path = t.split("::")[0]
    parts = path.split("/")
    if parts[1] == "unit" and len(parts) > 3:
        return "unit/" + parts[2]
    if parts[1] == "features":
        return "features/" + parts[2].replace("test_", "").replace(".py", "")
    return "/".join(parts[1:3]).replace(".py", "")


by_layer = collections.defaultdict(float)
by_area = collections.defaultdict(float)
for t, s in per_test.items():
    by_layer[layer(t)] += s
    by_area[area(t)] += s
bar_chart(
    out / "04-tests-by-layer.svg",
    "Test time by layer (one serial run)",
    sorted(by_layer.items(), key=lambda kv: -kv[1]),
    "s",
    note="pytest --durations=0, no workers; the gate runs them on parallel workers (ADR-26).",
)
bar_chart(
    out / "05-tests-by-area.svg",
    "Test time by area: the 15 slowest folders and files",
    sorted(by_area.items(), key=lambda kv: -kv[1])[:15],
    "s",
)
slow = sorted(per_test.items(), key=lambda kv: -kv[1])[:15]
bar_chart(
    out / "06-slowest-tests.svg",
    "The 15 slowest tests (outliers)",
    [(t.split("::")[-1][:46], s) for t, s in slow],
    "s",
    note="setup + call + teardown of one test.",
)
summary["tests"] = {
    "total_s": round(sum(per_test.values()), 1),
    "count": len(per_test),
    "by_layer": {k: round(v, 1) for k, v in by_layer.items()},
    "slowest": [[t, round(s, 2)] for t, s in slow],
}

# 7-8. QA scenarios: area, outliers.
qa = list(csv.DictReader((data / "qa_times.csv").open()))
by_qa_area = collections.defaultdict(float)
for r in qa:
    for a in r["areas"].split() or ["none"]:
        by_qa_area[a] += float(r["seconds"])
bar_chart(
    out / "07-qa-by-area.svg",
    "QA scenario time by area (a scenario counts in each of its areas)",
    sorted(by_qa_area.items(), key=lambda kv: -kv[1])[:14],
    "s",
    note=f"{len(qa)} scenarios, {sum(float(r['seconds']) for r in qa):.0f} s in all, run one by one.",
)
qslow = sorted(qa, key=lambda r: -float(r["seconds"]))[:12]
bar_chart(
    out / "08-slowest-qa-scenarios.svg",
    "The 12 slowest QA scenarios (outliers)",
    [(f"{r['id']} {r['title'][:36]}", float(r["seconds"])) for r in qslow],
    "s",
    note="7 scenarios that wait on real time (watch, overdue, locks) take 610 of 747 s; the median is 0.2 s.",
)
summary["qa"] = {
    "total_s": round(sum(float(r["seconds"]) for r in qa), 1),
    "count": len(qa),
    "slowest": [[r["id"], r["title"], float(r["seconds"])] for r in qslow],
}
(out / "summary.json").write_text(json.dumps(summary, indent=1))
print("ok")
