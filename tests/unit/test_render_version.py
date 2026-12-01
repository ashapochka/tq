"""Tests of ``render.format_version``: the one place the ``--version`` line is built."""

import pytest

from tq.render.hints import format_version


@pytest.mark.parametrize("version", ["3.4.5", "12.0.3", "1.0.0.dev1"])
def test_the_version_line_is_the_program_name_and_the_version(version: str) -> None:
    assert format_version("tq", version) == f"tq {version}"


def test_the_version_line_uses_the_command_it_is_given() -> None:
    assert format_version("tqx", "2.0") == "tqx 2.0"
