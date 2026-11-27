"""Tests of ``installed_version``: the version of the installed ``tq`` package."""

from importlib import metadata

from tq.cli.parsers import installed_version


def test_the_version_is_the_one_in_the_package_metadata() -> None:
    assert installed_version() == metadata.version("tq")
