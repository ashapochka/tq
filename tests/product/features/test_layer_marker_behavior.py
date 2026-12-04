"""A test in the features folder gets the behavior marker, not the unit one.

The time zone is not checked: on a machine whose zone is already UTC the fixture's
absence cannot be told apart, so only the markers are asserted.
"""

import pytest


def test_features_test_is_marked_behavior_only(request: pytest.FixtureRequest) -> None:
    assert request.node.get_closest_marker("behavior") is not None
    assert request.node.get_closest_marker("unit") is None
