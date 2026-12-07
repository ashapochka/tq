"""FT-H (ADR-41): a real copy of this repository into ``tmp_path``.

The library copies the real tree with its real map, profile and records; the copy is checked
against the source as ADR-41 lists it. Nothing is written outside ``tmp_path``.
"""

import re
from datetime import date
from pathlib import Path

import pytest

from support.profile_checks import (
    PROFILE_SECTIONS,
    project_terms,
    sections,
    term_problems,
)
from support.team_files import ROOT
from team_lib import core_copy, estimates, kinds, repo_map
from team_support.git_repo import git

TODAY = date(2026, 12, 7)


class Copy:
    """One real copy: where it went and what the source held before it."""

    def __init__(self, target: Path, estimates_before: list[estimates.Estimate]) -> None:
        self.target = target
        self.estimates_before = estimates_before
        self.keys = repo_map.read_keys(ROOT / repo_map.MAP_PATH)
        self.source_map = (ROOT / repo_map.MAP_PATH).read_text(encoding="utf-8")
        self.source_profile = (ROOT / "docs/team/profile.md").read_text(encoding="utf-8")

    def tracked(self, *paths: str) -> list[str]:
        out = git(ROOT, "ls-files", "-z", "--", *paths)
        return [name for name in out.split("\0") if name]


@pytest.fixture(scope="module")
def real_copy(tmp_path_factory: pytest.TempPathFactory) -> Copy:
    target = tmp_path_factory.mktemp("real-copy")
    record = ROOT / repo_map.read_keys(ROOT / repo_map.MAP_PATH)["estimates record"][0]
    before = estimates.read_estimates(record)
    core_copy.copy_core(ROOT, target, False, TODAY)
    return Copy(target, before)


def test_the_files_under_each_core_path_are_the_tracked_files(real_copy: Copy) -> None:
    paths = real_copy.keys["team core"]
    tracked = real_copy.tracked(*paths)

    copied = sorted(
        str(found.relative_to(real_copy.target))
        for found in real_copy.target.rglob("*")
        if found.is_file()
        and any(
            str(found.relative_to(real_copy.target)) == path
            or (path.endswith("/") and str(found.relative_to(real_copy.target)).startswith(path))
            for path in paths
        )
    )
    marked = real_copy.keys["estimates record"][0]

    assert copied == sorted(tracked)
    for name in tracked:
        if name != marked:  # the marker row is the one edit (ADR-41 rule 5.6)
            assert (real_copy.target / name).read_bytes() == (ROOT / name).read_bytes(), name


def test_the_profile_skeleton_has_the_profile_sections_and_script_labels(
    real_copy: Copy,
) -> None:
    text = (real_copy.target / "docs/team/profile.md").read_text(encoding="utf-8")

    parts = sections(text)

    assert tuple(parts) == PROFILE_SECTIONS
    assert parts["Scripts"] == [f"{label}: to fill in" for label in kinds.SCRIPT_LABELS]
    for name in PROFILE_SECTIONS:
        if name != "Scripts":
            assert parts[name] == ["to fill in"]


def test_the_map_skeleton_keeps_the_key_table_and_the_team_core_value(real_copy: Copy) -> None:
    text = (real_copy.target / repo_map.MAP_PATH).read_text(encoding="utf-8")

    assert repo_map.key_table(text) == repo_map.key_table(real_copy.source_map)
    assert repo_map.map_keys(text)["team core"] == real_copy.keys["team core"]


def _team_core_entries(text: str) -> list[tuple[int, str]]:
    """The (indent, path) of each backticked entry line in the ``## Team core`` section."""
    found: list[tuple[int, str]] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line == "## Team core"
        elif inside:
            entry = re.match(r"( *)- `([^`]+)`", line)
            if entry:
                found.append((len(entry.group(1)), entry.group(2)))
    return found


def test_every_team_core_entry_of_the_skeleton_map_exists_in_the_target(real_copy: Copy) -> None:
    text = (real_copy.target / repo_map.MAP_PATH).read_text(encoding="utf-8")

    entries = _team_core_entries(text)

    assert entries
    for _, path in entries:
        assert (real_copy.target / path).exists(), path


def test_no_sub_entry_of_the_skeleton_map_comes_before_its_parent(real_copy: Copy) -> None:
    text = (real_copy.target / repo_map.MAP_PATH).read_text(encoding="utf-8")
    parent = ""

    for indent, path in _team_core_entries(text):
        if indent == 0:
            parent = path
        else:
            assert parent, f"{path} has no parent line before it"
            assert path.startswith(parent), f"{path} is not under {parent}"


def test_every_table_key_is_carried_by_an_entry_or_listed_to_fill_in(real_copy: Copy) -> None:
    text = (real_copy.target / repo_map.MAP_PATH).read_text(encoding="utf-8")
    carried = set(repo_map.map_keys(text))
    after = text.split("## To fill in", 1)[1] if "## To fill in" in text else ""
    listed = set(re.findall(r"^- (.+?) \((?:one|many)\):", after, flags=re.MULTILINE))

    for key in repo_map.key_table(text):
        assert key in carried or key in listed, key
    assert not carried & listed


def test_the_copied_estimates_read_as_empty_and_the_source_is_unchanged(real_copy: Copy) -> None:
    record = repo_map.read_keys(ROOT / repo_map.MAP_PATH)["estimates record"][0]

    assert estimates.read_estimates(real_copy.target / record) == []
    assert estimates.read_estimates(ROOT / record) == real_copy.estimates_before


def test_the_copied_csv_run_records_hold_the_source_first_line(real_copy: Copy) -> None:
    folder = real_copy.keys["run records"][0]
    names = [
        n for n in real_copy.tracked(folder) if n.endswith(".csv") and "/" not in n[len(folder) :]
    ]

    assert names
    for name in names:
        first = (ROOT / name).read_text(encoding="utf-8").splitlines()[0]
        assert (real_copy.target / name).read_text(encoding="utf-8").splitlines() == [first]


def test_the_copied_retro_records_are_empty(real_copy: Copy) -> None:
    folder = real_copy.target / real_copy.keys["run records"][0]

    assert (folder / ".retro").read_text(encoding="utf-8") == ""
    assert not (folder / "retro").exists()
    log = (folder / "retro-log.md").read_text(encoding="utf-8")
    assert not [line for line in log.splitlines() if line.startswith("## ")]


def test_the_domain_skills_folder_holds_the_readme_only(real_copy: Copy) -> None:
    folder = real_copy.target / real_copy.keys["domain skills"][0]

    assert [p.name for p in folder.rglob("*") if p.is_file()] == ["README.md"]


def test_no_project_term_appears_in_either_skeleton(real_copy: Copy) -> None:
    terms = project_terms(real_copy.source_profile, real_copy.keys)

    assert terms
    for name in ("docs/team/profile.md", "STRUCTURE.md"):
        text = (real_copy.target / name).read_text(encoding="utf-8")
        assert term_problems(name, text, terms) == []
