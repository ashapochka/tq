"""Layout of the test folders: tests/<area>/<layer>/... (ADR-26 decision 3)."""

from pathlib import Path

TESTS = Path(__file__).resolve().parents[2]

AREAS = ("product", "tooling", "records", "team", "shared")
LAYERS = ("unit", "features", "e2e")
EXEMPT = ("support", "fixtures")
KNOWN_CONFTESTS = ("conftest.py", "product/e2e/conftest.py")


def _is_test_file(path: Path) -> bool:
    return path.is_file() and (
        (path.name.startswith("test_") and path.suffix == ".py") or path.suffix == ".feature"
    )


def stray_tests(tests: Path) -> list[Path]:
    """Test and feature files outside tests/<area>/<layer>/ (support and fixtures exempt)."""
    strays: list[Path] = []
    for path in sorted(tests.rglob("*")):
        if not _is_test_file(path):
            continue
        parts = path.relative_to(tests).parts
        if parts[0] in EXEMPT:
            continue
        if (
            len(parts) < 3
            or parts[0] not in AREAS
            or parts[1] not in LAYERS
            or (parts[1] in ("features", "e2e") and parts[0] != "product")
        ):
            strays.append(path)
    return strays


def old_layer_files(tests: Path) -> list[Path]:
    """Test, feature and conftest files under tests/unit, tests/features, tests/e2e."""
    found: list[Path] = []
    for layer in LAYERS:
        folder = tests / layer
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            if _is_test_file(path) or (path.is_file() and path.name == "conftest.py"):
                found.append(path)
    return found


def stray_conftests(tests: Path) -> list[Path]:
    """conftest.py files other than the two known ones."""
    known = {tests / name for name in KNOWN_CONFTESTS}
    return [path for path in sorted(tests.rglob("conftest.py")) if path not in known]


def _listing(paths: list[Path]) -> str:
    return "\n".join(str(path.relative_to(TESTS)) for path in paths)


def _touch(root: Path, *names: str) -> None:
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")


def test_every_test_lies_at_area_and_layer() -> None:
    strays = stray_tests(TESTS)
    assert not strays, f"tests outside tests/<area>/<layer>/:\n{_listing(strays)}"


def test_no_test_file_under_the_old_layer_folders() -> None:
    old = old_layer_files(TESTS)
    assert not old, f"files under tests/unit, tests/features or tests/e2e:\n{_listing(old)}"


def test_conftest_only_at_the_two_known_places() -> None:
    strays = stray_conftests(TESTS)
    assert not strays, f"unexpected conftest.py:\n{_listing(strays)}"


def test_sample_tree_walkers_find_strays(tmp_path: Path) -> None:
    _touch(
        tmp_path,
        "conftest.py",
        "support/test_helper.py",
        "fixtures/a.feature",
        "product/unit/test_ok.py",
        "product/features/ok.feature",
        "product/e2e/conftest.py",
        "unit/test_old.py",
        "unit/conftest.py",
        "features/old.feature",
        "tooling/e2e/test_wrong_area.py",
        "shared/features/wrong.feature",
        "records/unit/sub/conftest.py",
        "product/test_no_layer.py",
    )
    (tmp_path / "e2e" / "__pycache__").mkdir(parents=True)
    (tmp_path / "e2e" / "__pycache__" / "test_x.cpython-312.pyc").write_text("")

    assert {p.relative_to(tmp_path).as_posix() for p in stray_tests(tmp_path)} == {
        "unit/test_old.py",
        "features/old.feature",
        "tooling/e2e/test_wrong_area.py",
        "shared/features/wrong.feature",
        "product/test_no_layer.py",
    }
    assert {p.relative_to(tmp_path).as_posix() for p in old_layer_files(tmp_path)} == {
        "unit/test_old.py",
        "unit/conftest.py",
        "features/old.feature",
    }
    assert {p.relative_to(tmp_path).as_posix() for p in stray_conftests(tmp_path)} == {
        "unit/conftest.py",
        "records/unit/sub/conftest.py",
    }


def test_area_team_is_known_and_its_helper_folders_hold_no_test_file(tmp_path: Path) -> None:
    _touch(
        tmp_path,
        "team/unit/test_ok.py",
        "team/unit/sub/test_deep.py",
        "team/team_support/test_helper.py",
        "team/fixtures/test_sample.py",
        "team/fixtures/notes/a.feature",
        "team/team_support/notify_env.py",
        "team/features/ok.feature",
    )
    assert {p.relative_to(tmp_path).as_posix() for p in stray_tests(tmp_path)} == {
        "team/team_support/test_helper.py",
        "team/fixtures/test_sample.py",
        "team/fixtures/notes/a.feature",
        "team/features/ok.feature",
    }
    assert "team" in AREAS


def test_sample_tree_of_the_right_layout_has_no_strays(tmp_path: Path) -> None:
    _touch(
        tmp_path,
        "conftest.py",
        "product/e2e/conftest.py",
        "product/unit/cli/test_a.py",
        "tooling/unit/test_b.py",
        "shared/unit/test_c.py",
    )
    assert stray_tests(tmp_path) == []
    assert old_layer_files(tmp_path) == []
    assert stray_conftests(tmp_path) == []
