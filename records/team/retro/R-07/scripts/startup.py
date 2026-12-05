# ruff: noqa: E501, D103 -- R-07's one-off analysis scripts, kept as the record of how its charts were made; B-114 rebuilds them as notebooks
"""Measure an installed command's wall time as ADR-14's spike did: N runs, median and p95.

Usage: python startup.py TQ_EXECUTABLE DATA_HOME RUNS ROUNDS [ARGS...]
Each round runs the command RUNS times (after 3 warm-up runs) and prints median and p95 in ms.
"""

import os
import statistics
import subprocess
import sys
import time

exe, data_home, runs, rounds, *args = sys.argv[1:]
env = dict(os.environ, XDG_DATA_HOME=data_home, TZ="Europe/Kyiv")


def once() -> float:
    start = time.perf_counter()
    subprocess.run(
        [exe, *args], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False
    )
    return (time.perf_counter() - start) * 1000


for _ in range(int(os.environ.get("WARMUP", "3"))):
    once()
for r in range(int(rounds)):
    times = sorted(once() for _ in range(int(runs)))
    p95 = times[int(len(times) * 0.95) - 1]
    print(
        f"round {r + 1}: median {statistics.median(times):.1f} ms, p95 {p95:.1f} ms, min {times[0]:.1f}"
    )
