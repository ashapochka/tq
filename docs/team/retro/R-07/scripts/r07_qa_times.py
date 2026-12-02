"""R-07 time analysis, part 2: time per QA scenario, by area, without changing the QA runner.

Usage (from the repo root): uv run python <this file> OUT_CSV
Installs tq once (as qa_run.py does), runs every scenario one by one through the runner's own
``run_scenarios``, and writes one row per scenario: id, title, file, areas, seconds, outcome.
"""

import csv
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, "scripts")
from qa_lib.files import install_tq, load_scenarios
from qa_lib.runner import run_scenarios

TIMEOUT = 60.0
out = Path(sys.argv[1])
qa = Path("qa")
areas_map = json.loads((qa / "areas.json").read_text())
scenarios = load_scenarios(qa)
rows = []
with tempfile.TemporaryDirectory(prefix="qa-time-") as temp:
    work = Path(temp)
    start = time.perf_counter()
    tq = install_tq(Path("."), work / "install")
    install_seconds = time.perf_counter() - start
    for scenario in scenarios:
        t0 = time.perf_counter()
        [result] = run_scenarios([scenario], tq, work / "sandboxes", TIMEOUT)
        seconds = time.perf_counter() - t0
        tags = sorted(scenario.tags)
        rows.append(
            [
                scenario.id,
                scenario.title,
                scenario.source,
                " ".join(tags),
                round(seconds, 2),
                result.status,
            ]
        )
with out.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "title", "file", "areas", "seconds", "outcome"])
    w.writerows(rows)
print(f"install {install_seconds:.1f}s; {len(rows)} scenarios, {sum(r[4] for r in rows):.0f}s")
