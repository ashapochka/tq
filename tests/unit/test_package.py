"""Tests of the package-level constants."""

import tq


def test_command_name_is_tq() -> None:
    assert tq.COMMAND_NAME == "tq"
