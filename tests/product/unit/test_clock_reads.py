"""The product reads the wall clock only through ``datetime.datetime.now`` (ADR-28)."""

from pathlib import Path

from support.clock_reads import clock_reads

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "src" / "tq"


def test_every_clock_read_in_tq_is_a_now_call_the_shim_moves() -> None:
    """Fitness test 1: the shim replaces ``datetime.datetime.now`` and nothing else."""
    reads = {
        str(p.relative_to(REPO)): clock_reads(p.read_text()) for p in sorted(SRC.rglob("*.py"))
    }
    other = {path: names for path, names in reads.items() if set(names) - {"now"}}
    assert other == {}
