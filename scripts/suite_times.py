"""Time the test suite or the QA pack and write the times as a team record.

Usage: ``uv run python scripts/suite_times.py {tests,qa} [--out FILE]``

``tests`` runs the whole test suite once, serially, and writes ``test-times.csv``
(one row per test, the slowest first). ``qa`` installs ``tq`` into a throwaway place, runs
each QA scenario alone and writes ``qa-times.csv`` (one row per scenario). Both files go
to the run records folder, unless ``--out`` names another.

Exit status: 0 the times were written; 1 the test run failed (nothing is written);
2 a usage error; 3 a file could not be read or written.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

import core_path  # noqa: F401 -- puts the team core on sys.path (ADR-39)
from qa_lib.files import install_tq, load_scenarios
from qa_lib.locations import SandboxError
from qa_lib.model import ScenarioError
from qa_lib.runner import run_scenarios
from team_lib import records
from team_lib.csvfile import Row, write_rows

REPO = Path(__file__).resolve().parents[1]
TEST_HEADER = ["test", "layer", "area", "seconds"]
QA_HEADER = ["id", "title", "areas", "seconds", "outcome"]
PYTEST_TIMEOUT_SECONDS = 1800
QA_SCENARIO_TIMEOUT_SECONDS = 60
DURATION_LINE = re.compile(r"^(\d+(?:\.\d+)?)s (?:setup|call|teardown)\s+(\S.*?)\s*$", re.MULTILINE)


def parse_durations(text: str) -> dict[str, float]:
    """Sum the setup, call and teardown seconds of each test in pytest's durations report."""
    totals: dict[str, float] = defaultdict(float)
    for seconds, test in DURATION_LINE.findall(text):
        totals[test] += float(seconds)
    return dict(totals)


def layer_of(test: str) -> str:
    """The test layer: the third part of the path (``tests/<area>/<layer>/...``)."""
    return test.split("/")[2]


def area_of(test: str) -> str:
    """The test's area: its area folder, then its ``unit`` folder, feature, or file."""
    parts = test.split("::")[0].removesuffix(".py").split("/")
    area, layer = parts[1], parts[2]
    if layer == "unit" and len(parts) > 4:
        return f"{area}/unit/{parts[3]}"
    if layer == "features":
        return f"{area}/features/" + parts[3].removeprefix("test_")
    return f"{area}/{layer}/{parts[3]}"


def test_rows(durations: dict[str, float]) -> list[Row]:
    """One row per test, the most seconds first."""
    ordered = sorted(durations.items(), key=lambda item: -item[1])
    return [
        {"test": test, "layer": layer_of(test), "area": area_of(test), "seconds": f"{seconds:.3f}"}
        for test, seconds in ordered
    ]


def _time_tests(out: Path) -> int:
    command = [
        sys.executable, "-m", "pytest", "--durations=0", "--durations-min=0", "-n", "0",
        "--no-cov", "-q", "-p", "no:cacheprovider",
    ]  # fmt: skip
    started = time.monotonic()
    try:
        done = subprocess.run(
            command, cwd=REPO, capture_output=True, text=True, timeout=PYTEST_TIMEOUT_SECONDS
        )
    except subprocess.TimeoutExpired:
        print(f"the test run timed out after {PYTEST_TIMEOUT_SECONDS} s; nothing was written")
        return 1
    if done.returncode != 0:
        print(f"the test run failed (exit {done.returncode}); nothing was written")
        return 1
    durations = parse_durations(done.stdout)
    if not durations:
        print("the test run gave no durations; nothing was written")
        return 1
    rows = test_rows(durations)
    return _write(out, TEST_HEADER, rows, time.monotonic() - started)


def _time_qa(out: Path) -> int:
    try:
        scenarios = load_scenarios(REPO / "qa")
    except (OSError, ScenarioError) as error:
        print(f"cannot read the QA scenarios: {error}")
        return 3
    root = Path(tempfile.mkdtemp(prefix="suite-times-"))
    try:
        try:
            tq = install_tq(REPO, root / "install")
        except (subprocess.CalledProcessError, SandboxError, OSError) as error:
            print(f"cannot install tq: {error}")
            return 3
        rows: list[Row] = []
        for scenario in scenarios:
            started = time.monotonic()
            (result,) = run_scenarios([scenario], tq, root / "work", QA_SCENARIO_TIMEOUT_SECONDS)
            rows.append(
                {
                    "id": scenario.id,
                    "title": scenario.title,
                    "areas": " ".join(sorted(scenario.tags)),
                    "seconds": f"{time.monotonic() - started:.2f}",
                    "outcome": result.status,
                }
            )
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return _write(out, QA_HEADER, rows, sum(float(row["seconds"]) for row in rows))


def _write(out: Path, header: list[str], rows: list[Row], seconds: float) -> int:
    try:
        write_rows(out, header, rows)
    except OSError as error:
        print(f"cannot write {out}: {error}")
        return 3
    print(f"wrote {len(rows)} rows to {out} ({seconds:.1f} s in all)")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the named measurement and write its record."""
    parser = argparse.ArgumentParser(description="Time the test suite or the QA pack.")
    parser.add_argument("what", choices=["tests", "qa"])
    try:
        home = records.map_path(records.RUN_RECORDS_KEY)
    except ValueError as error:
        parser.error(str(error))
    parser.add_argument(
        "--out",
        type=Path,
        help=(f"the file to write (default: {home / 'test-times.csv'} or {home / 'qa-times.csv'})"),
    )
    args = parser.parse_args(argv)
    if args.what == "tests":
        return _time_tests(args.out or records.default_records() / "test-times.csv")
    return _time_qa(args.out or records.default_records() / "qa-times.csv")


if __name__ == "__main__":
    sys.exit(main())
