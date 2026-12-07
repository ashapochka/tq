"""The rules a notebook must meet to be committed: the imports a code cell may make."""

from typing import Any

import pytest

from team_lib import notebook_rules


def one_cell(source: str) -> dict[str, Any]:
    cell = {"cell_type": "code", "id": "a", "metadata": {}, "source": source, "outputs": []}
    return notebook_rules.clean({"cells": [cell], "metadata": {}})


@pytest.mark.parametrize("source", ["from json import dumps", "from team_lib import records"])
def test_a_from_import_of_an_allowed_module_is_no_problem(source: str) -> None:
    assert notebook_rules.problems(one_cell(source)) == []


def test_a_from_import_of_a_foreign_module_is_named() -> None:
    assert notebook_rules.problems(one_cell("from pandas.core import frame")) == [
        "cell 1: an import of pandas"
    ]
