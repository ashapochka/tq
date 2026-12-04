"""A unit test nested below its layer folder gets the unit marker and the UTC zone."""

import os

import pytest


def test_nested_unit_test_is_marked_and_runs_in_utc(
    request: pytest.FixtureRequest,
) -> None:
    assert request.node.get_closest_marker("unit") is not None
    assert os.environ["TZ"] == "UTC"
