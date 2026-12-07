"""Unit tests for the real-records guard (B-140)."""

from pathlib import Path

import pytest

from support.records_guard import changes, guarded_folders, records_kept, snapshot, verify

MESSAGE = "the real records or docs changed while this test ran:"
HINT = (
    "  (if this test wrote them, write to tmp_path or set TEAM_RECORDS; "
    "a test on another worker, or an edit made during the run, also shows here)"
)


def _stamp(path: Path) -> tuple[int, int]:
    info = path.stat()
    return (info.st_mtime_ns, info.st_size)


def test_snapshot_lists_nested_files_with_stamps(tmp_path: Path) -> None:
    (tmp_path / "a" / "b").mkdir(parents=True)
    top = tmp_path / "a" / "one.txt"
    deep = tmp_path / "a" / "b" / "two.txt"
    top.write_text("1")
    deep.write_text("22")
    other = tmp_path / "c"
    other.mkdir()
    third = other / "three.txt"
    third.write_text("333")

    result = snapshot([tmp_path / "a", other])

    assert result == {top: _stamp(top), deep: _stamp(deep), third: _stamp(third)}


def test_snapshot_missing_folder_adds_nothing(tmp_path: Path) -> None:
    assert snapshot([tmp_path / "missing"]) == {}


def test_changes_empty_when_equal() -> None:
    stamps = {Path("/x/a"): (1, 2)}
    assert changes(stamps, dict(stamps)) == []


def test_changes_added() -> None:
    assert changes({}, {Path("/x/a"): (1, 2)}) == ["added: /x/a"]


def test_changes_removed() -> None:
    assert changes({Path("/x/a"): (1, 2)}, {}) == ["removed: /x/a"]


def test_changes_new_mtime_same_size() -> None:
    before = {Path("/x/a"): (1, 2)}
    after = {Path("/x/a"): (5, 2)}
    assert changes(before, after) == ["changed: /x/a"]


def test_changes_new_size() -> None:
    before = {Path("/x/a"): (1, 2)}
    after = {Path("/x/a"): (1, 9)}
    assert changes(before, after) == ["changed: /x/a"]


def test_changes_sorted_by_path_across_kinds() -> None:
    before = {Path("/x/b"): (1, 1), Path("/x/c"): (1, 1), Path("/x/d"): (1, 1)}
    after = {Path("/x/a"): (1, 1), Path("/x/b"): (2, 1), Path("/x/c"): (1, 1)}
    assert changes(before, after) == [
        "added: /x/a",
        "changed: /x/b",
        "removed: /x/d",
    ]


def test_verify_passes_when_nothing_changed(tmp_path: Path) -> None:
    (tmp_path / "f.txt").write_text("same")
    before = snapshot([tmp_path])
    verify(before, [tmp_path])


def test_verify_fails_with_exact_message_when_file_written(tmp_path: Path) -> None:
    target = tmp_path / "f.txt"
    target.write_text("old")
    before = snapshot([tmp_path])
    target.write_text("new content")

    with pytest.raises(pytest.fail.Exception) as excinfo:
        verify(before, [tmp_path])

    assert str(excinfo.value) == f"{MESSAGE}\n  changed: {target}\n{HINT}"


def test_verify_fails_when_file_added(tmp_path: Path) -> None:
    before = snapshot([tmp_path])
    (tmp_path / "new.txt").write_text("x")
    with pytest.raises(pytest.fail.Exception, match="added: "):
        verify(before, [tmp_path])


def test_verify_fails_when_file_removed(tmp_path: Path) -> None:
    target = tmp_path / "gone.txt"
    target.write_text("x")
    before = snapshot([tmp_path])
    target.unlink()
    with pytest.raises(pytest.fail.Exception, match="removed: "):
        verify(before, [tmp_path])


def test_guarded_folders_are_records_and_docs_under_root(tmp_path: Path) -> None:
    assert guarded_folders(tmp_path) == (tmp_path / "records", tmp_path / "docs")


@pytest.mark.parametrize("name", ["records", "docs"])
def test_records_kept_fails_when_file_written_in_guarded_folder(tmp_path: Path, name: str) -> None:
    (tmp_path / name).mkdir()
    with pytest.raises(pytest.fail.Exception, match="added: "), records_kept(tmp_path):
        (tmp_path / name / "new.txt").write_text("x")


def test_records_kept_names_the_given_period_in_the_header(tmp_path: Path) -> None:
    (tmp_path / "records").mkdir()
    with (
        pytest.raises(pytest.fail.Exception) as excinfo,
        records_kept(tmp_path, during="the test session"),
    ):
        (tmp_path / "records" / "new.txt").write_text("x")

    header = "the real records or docs changed while the test session ran:"
    assert str(excinfo.value).startswith(header)


def test_records_kept_passes_when_nothing_changed(tmp_path: Path) -> None:
    (tmp_path / "records").mkdir()
    with records_kept(tmp_path):
        pass


def test_records_kept_yields_the_guarded_folders(tmp_path: Path) -> None:
    with records_kept(tmp_path) as folders:
        assert folders == guarded_folders(tmp_path)


def test_guard_fixtures_guard_the_repository_root(
    real_records_unchanged: tuple[Path, Path],
    real_records_unchanged_in_session: tuple[Path, Path],
) -> None:
    root = Path(__file__).resolve().parents[3]
    expected = guarded_folders(root)
    assert real_records_unchanged == expected
    assert real_records_unchanged_in_session == expected
    for folder in expected:
        assert folder.is_dir()
