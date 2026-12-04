"""Tests of the package-level names."""

import tq


def test_the_package_keeps_no_command_name_constant() -> None:
    # The command name is configured (src/tq/config.toml) and passed down as settings (ADR-22).
    assert not hasattr(tq, "COMMAND_NAME")
