"""Tests of the test cells of the outlier tables (D6): the first path part is dropped."""

import pytest

from team_lib import kpis

TIMES = "\N{MULTIPLICATION SIGN}"  # written by name: the linter flags the sign in a string


def row_of(test_id: str) -> str:
    tests = [{"test": f"x/a.py::test_{n}", "seconds": "0.10"} for n in range(3)]
    tests.append({"test": test_id, "seconds": "5.00"})
    lines = kpis.outlier_tables([], tests, [], ["a"], 3.0, 5)
    (line,) = [row for row in lines if row.endswith(f"| 5.00 | 50{TIMES} |")]
    return line


@pytest.mark.parametrize("first", ["tests", "src", "spec"])
def test_the_first_path_part_is_dropped_whatever_it_is(first: str) -> None:
    line = row_of(f"{first}/unit/test_foo.py::test_big")
    assert line == f"| big | `unit/test_foo.py` | 5.00 | 50{TIMES} |"


def test_a_path_without_a_slash_is_kept() -> None:
    assert row_of("test_foo.py::test_big") == f"| big | `test_foo.py` | 5.00 | 50{TIMES} |"
