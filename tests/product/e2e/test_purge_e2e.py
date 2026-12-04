"""End-to-end tests of ``purge``: the installed command, whose standard input is a pipe."""

import subprocess
from pathlib import Path

NO_TERMINAL = (
    "tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. "
    "Add --yes to erase without asking.\n"
)


def test_a_purged_task_is_gone_for_good(tq) -> None:
    assert tq("add", "buy milk").returncode == 0
    assert tq("rm", "1").returncode == 0

    erased = tq("purge", "--yes", "1")
    assert (erased.returncode, erased.stdout, erased.stderr) == (0, "erased #1  buy milk\n", "")

    restored = tq("restore", "1")
    assert (restored.returncode, restored.stdout) == (1, "")
    assert restored.stderr == "tq: There is no task #1.\n"
    assert tq("list", "--bin").stdout == "Nothing in the bin.\n"


def test_purge_without_yes_and_without_a_terminal_is_refused(tq) -> None:
    assert tq("add", "buy milk").returncode == 0
    assert tq("rm", "1").returncode == 0

    refused = tq("purge", "1")
    assert (refused.returncode, refused.stdout, refused.stderr) == (1, "", NO_TERMINAL)
    (bin_line,) = tq("list", "--bin").stdout.splitlines()
    assert bin_line.endswith("  buy milk")


def test_purge_with_standard_input_closed_is_refused_without_a_traceback(
    tq, tq_executable: Path, tq_env: dict[str, str]
) -> None:
    assert tq("add", "buy milk").returncode == 0
    assert tq("rm", "1").returncode == 0

    # `<&-` closes file descriptor 0, so Python sets sys.stdin to None.
    refused = subprocess.run(
        ["sh", "-c", 'exec "$0" "$@" <&-', str(tq_executable), "purge", "1"],
        capture_output=True,
        text=True,
        env=tq_env,
        timeout=60,
        check=False,
    )
    assert "Traceback" not in refused.stderr
    assert (refused.returncode, refused.stdout, refused.stderr) == (1, "", NO_TERMINAL)
    (bin_line,) = tq("list", "--bin").stdout.splitlines()
    assert bin_line.endswith("  buy milk")
