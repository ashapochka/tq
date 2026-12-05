"""The architecture candidates script on the real tree: it reads ``src/tq`` and the docs."""

from pathlib import Path

import architecture_candidates as script

ROOT = Path(__file__).resolve().parents[3]


def test_the_real_tree_has_no_forbidden_edges_and_every_section() -> None:
    lines = script.report(ROOT, [], {}, ("", ""))
    assert not [line for line in lines if line.startswith("FORBIDDEN")]
    assert "## backend-errors-in-contracts" in lines
    assert any(line.startswith("cli -> ") for line in lines)
