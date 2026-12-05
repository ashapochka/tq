"""The QA records: the files of ``qa/`` are all there."""

from pathlib import Path

import pytest

QA = Path(__file__).resolve().parents[3] / "qa"


@pytest.mark.parametrize("name", ["README.md", "charters.md", "areas.json", "DEFECTS.md", "LOG.md"])
def test_the_qa_files_exist(name: str) -> None:
    assert (QA / name).is_file(), f"qa/{name} is missing"
