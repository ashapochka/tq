"""Tests of ``render.format_version``: the one place the ``--version`` line is built."""

import pytest

from tq.render import format_version


@pytest.mark.parametrize("version", ["0.1.0", "12.0.3", "1.0.0.dev1"])
def test_the_version_line_is_the_program_name_and_the_version(version: str) -> None:
    assert format_version(version) == f"tq {version}"
