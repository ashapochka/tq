"""The core copy command and its two library modules (ADR-41, FT-I), on a sample repository.

The sample is built in ``tmp_path`` with ``git()``. ``main(argv)`` finds its source from the
location of ``copy_core.py`` (ADR-41 rule 2), so the in-process tests point the module's
``__file__`` at the sample.
"""

import errno
import os
import re
import subprocess
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest

import copy_core
from team_lib import core_copy, estimates, kinds, skeletons
from team_lib.core_copy import CopyRefused
from team_support.git_repo import git

TODAY = date(2026, 12, 7)
NEXT_LINE = "next: follow the team-adoption skill (.claude/skills/team-adoption/SKILL.md)"

MAP = """# Sample map

Where things live.

## Keys

| Key | Count | What it is |
|---|---|---|
| team core | many | the files a copy carries |
| estimates record | one | the estimates |
| source | one | the product's code |
| deploy notes | many | how to deploy |

## Entries

- `core/` (key: team core): the core code.
  - `core/sub/`: a deeper folder.
- `docs/team/` (key: team folder): the team folder.
- `docs/team/estimates.md` (keys: team core, estimates record): the estimates.
- `records/team/` (key: run records): the run records.
- `.claude/domain-skills/` (key: domain skills): the domain skills.
- `src/` (key: source): the product's code.
- `deploy/` (key: deploy notes): how to deploy.
"""

PROFILE = """# Team profile

Facts about acme.

## Product
- name: `acme`
- command: `acme`

## Gates
- all: `uv run pytest`

## Scripts
- harvest: `scripts/team/harvest.py`
"""

HEADER_ROW = "| " + " | ".join(estimates.HEADER) + " |"
SEPARATOR_ROW = "|" + "---|" * len(estimates.HEADER)
OLD_ROW = "| old-change | 2026-01-05 | small | team | 1 | 2 | 1-2 | 1.5 | 10-20 | 15 |"
ESTIMATES = f"# Estimates\n\nHead.\n\n{HEADER_ROW}\n{SEPARATOR_ROW}\n{OLD_ROW}\n\nNotes below.\n"
RETRO_LOG = "# Retro log\n\nThe format note.\n\n## 2026-01-01 first retro\nentry body\n"
CSV = "when,secs\n2026-01-01,3\n"
README = "# Domain skills\n\nTheir form.\n"


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_source(
    tmp_path: Path, *, untracked: bool = False, init: bool = True, map_text: str = MAP
) -> Path:
    """A small repository: a map, a profile, core files, run records, a domain skills folder."""
    source = tmp_path / "source"
    source.mkdir()
    _write(source, "STRUCTURE.md", map_text)
    _write(source, ".gitignore", "__pycache__/\n")
    _write(source, "core/a.py", "print('a')\n")
    _write(source, "core/sub/b.py", "print('b')\n")
    _write(source, "core/__pycache__/a.pyc", "cache")
    _write(source, "src/app.py", "app\n")
    _write(source, "docs/team/profile.md", PROFILE)
    _write(source, "docs/team/estimates.md", ESTIMATES)
    _write(source, "records/team/suite-times.csv", CSV)
    _write(source, "records/team/retro-log.md", RETRO_LOG)
    _write(source, "records/team/.retro", "archive-1\n")
    _write(source, "records/team/state.json", '{"a": 1}\n')
    _write(source, "records/team/retro/notes.md", "notes\n")
    _write(source, ".claude/domain-skills/README.md", README)
    _write(source, ".claude/domain-skills/pricing/SKILL.md", "skill\n")
    if init:
        git(source, "init")
        git(source, "add", "-A")
        git(source, "commit", "-m", "sample")
    if untracked:
        _write(source, "core/scratch.py", "scratch\n")
    return source


def tree(root: Path) -> dict[str, bytes]:
    """Every file under ``root`` (not ``.git``) with its content."""
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }


@pytest.fixture
def target(tmp_path: Path) -> Path:
    folder = tmp_path / "target"
    folder.mkdir()
    return folder


Runner = Callable[..., tuple[int, str, str]]


@pytest.fixture
def run_main(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Runner:
    """Run ``main(argv)`` with the sample ``source`` as the repository the command lives in."""

    def run(source: Path, *argv: str) -> tuple[int, str, str]:
        monkeypatch.setattr(
            copy_core, "__file__", str(source / "scripts" / "team" / "copy_core.py")
        )
        code = copy_core.main(list(argv))
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    return run


# --- the library ---------------------------------------------------------------------


def test_copy_core_copies_tracked_core_files_only(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path, untracked=True)

    result = core_copy.copy_core(source, target, False, TODAY)

    assert (target / "core/a.py").read_text() == "print('a')\n"
    assert (target / "core/sub/b.py").read_text() == "print('b')\n"
    assert not (target / "core/__pycache__").exists()
    assert not (target / "core/scratch.py").exists()
    assert not (target / "src").exists()
    assert result.copied == 3
    assert result.written == 7
    assert result.replaced == []
    assert result.warnings == []


def test_copy_core_writes_run_records_by_kind(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)

    core_copy.copy_core(source, target, False, TODAY)

    records = target / "records/team"
    assert (records / "suite-times.csv").read_text().splitlines() == ["when,secs"]
    log = (records / "retro-log.md").read_text()
    assert log.startswith("# Retro log")
    assert "The format note." in log
    assert "## " not in log
    assert "entry body" not in log
    assert (records / ".retro").read_text() == ""
    assert (records / "state.json").read_text() == ""
    assert not (records / "retro").exists()


METRICS_HEADER = "time,change,source,commit,area,files"


def test_copy_core_writes_the_code_metrics_record_as_its_header_alone(
    tmp_path: Path, target: Path
) -> None:
    # Passes before the code changes: `_other_files` already writes any tracked CSV of the run
    # records folder as its header line (design D3), which this test pins for the new record.
    source = make_source(tmp_path)
    _write(
        source, "records/team/code-metrics.csv", METRICS_HEADER + "\n2026-12-10,x,record,a,src,2\n"
    )
    git(source, "add", "-A")
    git(source, "commit", "-m", "metrics")

    core_copy.copy_core(source, target, False, TODAY)

    copied = target / "records/team/code-metrics.csv"
    assert copied.read_text().splitlines() == [METRICS_HEADER]


def test_copy_core_domain_skills_gets_only_the_readme(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)

    core_copy.copy_core(source, target, False, TODAY)

    assert (target / ".claude/domain-skills/README.md").read_text() == README
    assert not (target / ".claude/domain-skills/pricing").exists()


def test_copy_core_appends_the_boundary_to_the_copied_estimates(
    tmp_path: Path, target: Path
) -> None:
    source = make_source(tmp_path)

    core_copy.copy_core(source, target, False, TODAY)

    copied = target / "docs/team/estimates.md"
    assert copied.read_text() == estimates.append_boundary(ESTIMATES, TODAY)
    assert estimates.read_estimates(copied) == []
    assert [row.change for row in estimates.read_estimates(source / "docs/team/estimates.md")] == [
        "old-change"
    ]
    assert (source / "docs/team/estimates.md").read_text() == ESTIMATES


def test_copy_core_writes_the_skeletons(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)

    core_copy.copy_core(source, target, False, TODAY)

    assert (target / "docs/team/profile.md").read_text() == skeletons.profile_skeleton(PROFILE)
    mapped = (target / "STRUCTURE.md").read_text()
    assert "## Keys" in mapped
    assert "- `core/` (key: team core): the core code." in mapped
    assert "`src/`" not in mapped


def test_copy_core_warns_about_a_dirty_core(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)
    _write(source, "core/a.py", "print('edited')\n")
    _write(source, "core/sub/b.py", "print('edited too')\n")

    result = core_copy.copy_core(source, target, False, TODAY)

    assert result.warnings == [
        "copy_core: warning: 2 core files have uncommitted changes, first core/a.py; "
        "copied as they are in the working tree"
    ]
    assert (target / "core/a.py").read_text() == "print('edited')\n"


def test_copy_core_a_tracked_edit_outside_the_core_gives_no_warning(
    tmp_path: Path, target: Path
) -> None:
    source = make_source(tmp_path)
    _write(source, "src/app.py", "edited\n")

    assert core_copy.copy_core(source, target, False, TODAY).warnings == []


def test_copy_core_ignores_a_git_dir_in_the_environment(
    tmp_path: Path, target: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = make_source(tmp_path)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "bogus"))

    result = core_copy.copy_core(source, target, False, TODAY)

    assert result.copied == 3
    assert (target / "core/a.py").is_file()


def test_copy_core_a_clean_core_gives_no_warning(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)

    assert core_copy.copy_core(source, target, False, TODAY).warnings == []


def test_copy_core_force_replaces_conflicts_and_lists_them(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)
    _write(target, "STRUCTURE.md", "old map")
    _write(target, "core/a.py", "old")
    _write(target, "keep.txt", "mine")

    result = core_copy.copy_core(source, target, True, TODAY)

    assert sorted(result.replaced) == ["STRUCTURE.md", "core/a.py"]
    assert (target / "core/a.py").read_text() == "print('a')\n"
    assert (target / "STRUCTURE.md").read_text() != "old map"
    assert (target / "keep.txt").read_text() == "mine"


def test_copy_core_force_without_conflicts_replaces_nothing(tmp_path: Path, target: Path) -> None:
    source = make_source(tmp_path)

    result = core_copy.copy_core(source, target, True, TODAY)

    assert result.replaced == []
    assert result.copied == 3


def test_copy_core_conflict_without_force_refuses_and_writes_nothing(
    tmp_path: Path, target: Path
) -> None:
    source = make_source(tmp_path)
    _write(target, "core/a.py", "old")
    _write(target, "STRUCTURE.md", "old map")
    before = tree(target)

    with pytest.raises(CopyRefused) as refused:
        core_copy.copy_core(source, target, False, TODAY)

    assert re.fullmatch(
        r"2 paths already exist, first (core/a\.py|STRUCTURE\.md); "
        r"nothing was written \(use --force to replace them\)",
        str(refused.value),
    )
    assert tree(target) == before


def test_copy_core_refuses_a_target_that_is_missing(tmp_path: Path) -> None:
    source = make_source(tmp_path)
    missing = tmp_path / "nope"

    with pytest.raises(CopyRefused) as refused:
        core_copy.copy_core(source, missing, False, TODAY)

    assert str(refused.value) == f"target {missing} does not exist"


# --- the skeletons -------------------------------------------------------------------


def _section(text: str, name: str) -> list[str]:
    lines: list[str] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line == f"## {name}"
        elif inside and line.strip():
            lines.append(line)
    return lines


def test_profile_skeleton_has_each_source_section_to_fill_in() -> None:
    text = skeletons.profile_skeleton(PROFILE)

    assert text.startswith("# ")
    headings = [line for line in text.splitlines() if line.startswith("## ")]
    assert headings == ["## Product", "## Gates", "## Scripts"]
    assert _section(text, "Product") == ["- to fill in"]
    assert _section(text, "Gates") == ["- to fill in"]
    assert "acme" not in text
    assert "harvest.py" not in text


def test_profile_skeleton_scripts_lists_each_label_to_fill_in() -> None:
    text = skeletons.profile_skeleton(PROFILE)

    assert _section(text, "Scripts") == [f"- {label}: to fill in" for label in kinds.SCRIPT_LABELS]


def test_map_skeleton_carries_keys_entries_and_lists_the_rest() -> None:
    written = ["core/", "core/a.py", "core/sub/b.py", "docs/team/estimates.md"]

    text = skeletons.map_skeleton(MAP, written)

    assert text.startswith("# ")
    table = [line for line in MAP.splitlines() if line.startswith("|")]
    assert all(line in text.splitlines() for line in table)
    assert _section(text, "Team core") == [
        "- `core/` (key: team core): the core code.",
        "  - `core/sub/`: a deeper folder.",
        "- `docs/team/estimates.md` (keys: team core, estimates record): the estimates.",
    ]
    assert _section(text, "To fill in") == [
        "- source (one): the product's code",
        "- deploy notes (many): how to deploy",
    ]
    assert "`src/`" not in text
    assert "`deploy/`" not in text


METRICS_MAP = """# Map

## Keys

| Key | Count | What it is |
|---|---|---|
| team core | many | the core |
| code metrics record | one | the code metrics record |
| metric areas | many | the folders the code metrics measure |

## Entries

- `core/` (key: team core): the core code.
- `records/team/code-metrics.csv` (key: code metrics record): the code metrics.
- `src/` (key: metric areas): the code.
- `tests/` (key: metric areas): the tests.
"""


def test_map_skeleton_carries_the_metrics_record_and_lists_the_metric_areas() -> None:
    # Passes before the code changes (design D3): the skeleton carries the entries of written
    # paths and lists every key without a carried entry from the keys table.
    written = ["core/", "records/team/code-metrics.csv"]

    text = skeletons.map_skeleton(METRICS_MAP, written)

    assert (
        "- `records/team/code-metrics.csv` (key: code metrics record): the code metrics."
        in text.splitlines()
    )
    assert _section(text, "To fill in") == [
        "- metric areas (many): the folders the code metrics measure"
    ]
    assert "`src/`" not in text


FOLDER_MAP = """# Map

## Keys

| Key | Count | What it is |
|---|---|---|
| team core | many | the core |
| team folder | one | the team folder |
| source | one | the product's code |

## Entries

- `docs/team/` (key: team folder): the team folder.
  - `docs/team/profile.md`: the profile.
  - `docs/team/retro/`: retro material.
- `scripts/`: the adapter folder.
  - `scripts/team/` (key: team core): the core.
- `src/` (key: source): the product's code.

## Other

| Key | Count | What it is |
|---|---|---|
| source | other | wrong text |
"""


def test_map_skeleton_carries_the_team_folder_with_its_written_sub_entries() -> None:
    written = ["docs/team/", "docs/team/profile.md", "scripts/team/", "scripts/team/a.py"]

    lines = skeletons.map_skeleton(FOLDER_MAP, written).splitlines()

    folder = lines.index("- `docs/team/` (key: team folder): the team folder.")
    assert lines[folder + 1] == "  - `docs/team/profile.md`: the profile."
    assert not [line for line in lines if "docs/team/retro/" in line]
    assert not [line for line in lines if "`scripts/`" in line]
    assert "- `scripts/team/` (key: team core): the core." in lines


def test_map_skeleton_moves_a_nested_root_and_its_sub_entries_up_by_the_same_indent() -> None:
    nested = FOLDER_MAP.replace(
        "  - `scripts/team/` (key: team core): the core.\n",
        "  - `scripts/team/` (key: team core): the core.\n    - `scripts/team/a.py`: a script.\n",
    )

    lines = skeletons.map_skeleton(nested, ["scripts/team/", "scripts/team/a.py"]).splitlines()

    root = lines.index("- `scripts/team/` (key: team core): the core.")
    assert lines[root + 1] == "  - `scripts/team/a.py`: a script."


def test_map_skeleton_describes_to_fill_in_from_the_keys_table_only() -> None:
    text = skeletons.map_skeleton(FOLDER_MAP, ["docs/team/", "scripts/team/"])

    assert _section(text, "To fill in") == ["- source (one): the product's code"]


def test_map_skeleton_with_every_key_carried_lists_nothing_to_fill_in() -> None:
    simple = (
        "# Map\n\n## Keys\n\n| Key | Count | What it is |\n|---|---|---|\n"
        "| team core | many | the core |\n\n## Entries\n\n- `core/` (key: team core): code.\n"
    )

    text = skeletons.map_skeleton(simple, ["core/"])

    assert _section(text, "To fill in") == []
    assert _section(text, "Team core") == ["- `core/` (key: team core): code."]


@pytest.mark.parametrize(
    ("name", "text", "expected"),
    [
        ("times.csv", "a,b\n1,2\n3,4\n", ["a,b"]),
        ("times.csv", "a,b", ["a,b"]),
        ("log.md", RETRO_LOG, ["# Retro log", "", "The format note.", ""]),
        ("log.md", "# Only heading\n", ["# Only heading"]),
        ("state.json", '{"a": 1}', []),
        (".retro", "x\n", []),
    ],
)
def test_empty_record_by_kind(name: str, text: str, expected: list[str]) -> None:
    assert skeletons.empty_record(name, text).splitlines() == expected


# --- the command ---------------------------------------------------------------------


def test_main_copies_and_prints_the_success_lines(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)

    code, out, err = run_main(source, str(target))

    assert code == 0
    assert err == ""
    assert out.splitlines() == [
        f"copied 3 core files, wrote 7 other files into {target}",
        NEXT_LINE,
    ]
    assert (target / "core/a.py").is_file()


def test_main_force_prints_each_replaced_path_first(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    _write(target, "STRUCTURE.md", "old map")
    _write(target, "core/a.py", "old")

    code, out, _ = run_main(source, "--force", str(target))

    lines = out.splitlines()
    assert code == 0
    assert len(lines) == 4
    assert set(lines[:2]) == {"replaced STRUCTURE.md", "replaced core/a.py"}
    assert lines[2] == f"copied 3 core files, wrote 7 other files into {target}"
    assert lines[3] == NEXT_LINE


def test_main_force_without_conflicts_prints_no_replaced_line(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)

    code, out, _ = run_main(source, "--force", str(target))

    assert code == 0
    assert not [line for line in out.splitlines() if line.startswith("replaced ")]


def test_main_prints_the_dirty_core_warning_and_still_exits_0(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    _write(source, "core/a.py", "print('edited')\n")

    code, _, err = run_main(source, str(target))

    assert code == 0
    assert err.splitlines() == [
        "copy_core: warning: 1 core files have uncommitted changes, first core/a.py; "
        "copied as they are in the working tree"
    ]


def test_main_a_missing_target_exits_2(tmp_path: Path, run_main: Runner) -> None:
    source = make_source(tmp_path)
    missing = tmp_path / "nope"

    code, out, err = run_main(source, str(missing))

    assert (code, out) == (2, "")
    assert err == f"copy_core: target {missing} does not exist\n"


def test_main_a_file_target_exits_2(tmp_path: Path, run_main: Runner) -> None:
    source = make_source(tmp_path)
    file_target = tmp_path / "afile"
    file_target.write_text("x")

    code, out, err = run_main(source, str(file_target))

    assert (code, out) == (2, "")
    assert err == f"copy_core: target {file_target} is not a folder\n"


def test_main_the_source_as_target_exits_2_and_writes_nothing(
    tmp_path: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    before = tree(source)

    code, out, err = run_main(source, str(source))

    assert (code, out) == (2, "")
    assert err == f"copy_core: target {source} is the source {source}\n"
    assert tree(source) == before


def test_main_a_target_inside_the_source_exits_2_and_writes_nothing(
    tmp_path: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    inner = source / "inner"
    inner.mkdir()
    before = tree(source)

    code, out, err = run_main(source, str(inner))

    assert (code, out) == (2, "")
    assert err == f"copy_core: target {inner} lies inside the source {source}\n"
    assert tree(source) == before


def test_main_a_target_holding_the_source_exits_2_and_writes_nothing(
    tmp_path: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    before = tree(tmp_path)

    code, out, err = run_main(source, str(tmp_path))

    assert (code, out) == (2, "")
    assert err == f"copy_core: target {tmp_path} holds the source {source}\n"
    assert tree(tmp_path) == before


def test_main_an_existing_path_without_force_exits_2_and_changes_nothing(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    _write(target, "STRUCTURE.md", "old map")
    before = tree(target)

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert err == (
        "copy_core: 1 paths already exist, first STRUCTURE.md; "
        "nothing was written (use --force to replace them)\n"
    )
    assert tree(target) == before


@pytest.mark.parametrize(
    "key", ["team core", "run records", "team folder", "domain skills", "estimates record"]
)
def test_main_a_missing_map_key_exits_2(
    tmp_path: Path, target: Path, run_main: Runner, key: str
) -> None:
    source = make_source(tmp_path, map_text=MAP.replace(key, "zzz"))

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert err == f"copy_core: map key {key} is missing or empty\n"
    assert tree(target) == {}


def test_main_a_deleted_tracked_core_file_is_left_out_and_counted(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    (source / "core/a.py").unlink()

    code, _, err = run_main(source, str(target))

    assert code == 0
    assert err.splitlines() == [
        "copy_core: warning: 1 core files have uncommitted changes, first core/a.py; "
        "copied as they are in the working tree"
    ]
    assert not (target / "core/a.py").exists()
    assert (target / "core/sub/b.py").is_file()


@pytest.mark.parametrize("force", [False, True])
def test_main_a_folder_in_the_way_of_a_file_exits_2_and_writes_nothing(
    tmp_path: Path, target: Path, run_main: Runner, force: bool
) -> None:
    source = make_source(tmp_path)
    (target / "core/a.py").mkdir(parents=True)
    before = tree(target)
    argv = ["--force", str(target)] if force else [str(target)]

    code, out, err = run_main(source, *argv)

    assert (code, out) == (2, "")
    assert err == (
        "copy_core: core/a.py is a folder in the target, where the copy writes a file; "
        "nothing was written\n"
    )
    assert tree(target) == before
    assert not (target / "STRUCTURE.md").exists()


@pytest.mark.parametrize("force", [False, True])
def test_main_a_file_in_the_way_of_a_folder_exits_2_and_writes_nothing(
    tmp_path: Path, target: Path, run_main: Runner, force: bool
) -> None:
    source = make_source(tmp_path)
    _write(target, "core", "a file")
    before = tree(target)
    argv = ["--force", str(target)] if force else [str(target)]

    code, out, err = run_main(source, *argv)

    assert (code, out) == (2, "")
    assert err == (
        "copy_core: core is a file in the target, where the copy needs a folder; "
        "nothing was written\n"
    )
    assert tree(target) == before
    assert not (target / "STRUCTURE.md").exists()


def test_main_a_write_that_fails_names_the_path_and_the_count(
    tmp_path: Path, target: Path, run_main: Runner, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = make_source(tmp_path)
    real_bytes = Path.write_bytes
    done: list[Path] = []

    def write_bytes(path: Path, data: bytes) -> int:
        if done:
            raise OSError(errno.ENOSPC, "No space left on device")
        done.append(path)
        return real_bytes(path, data)

    monkeypatch.setattr(Path, "write_bytes", write_bytes)

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert re.fullmatch(
        r"copy_core: cannot write \S*core/sub/b\.py: No space left on device; "
        r"1 files were written before it\n",
        err,
    )


def test_main_the_target_is_checked_before_the_map(tmp_path: Path, run_main: Runner) -> None:
    source = make_source(tmp_path, map_text=MAP.replace("team core", "zzz"))
    missing = tmp_path / "nope"

    code, out, err = run_main(source, str(missing))

    assert (code, out) == (2, "")
    assert err == f"copy_core: target {missing} does not exist\n"


def test_main_a_git_call_that_times_out_exits_2(
    tmp_path: Path, target: Path, run_main: Runner, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = make_source(tmp_path)

    def slow(*args: object, **kwargs: object) -> None:
        raise subprocess.TimeoutExpired("git", 60)

    monkeypatch.setattr(core_copy.subprocess, "run", slow)

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert err == f"copy_core: git did not answer within 60 s in {source}\n"
    assert tree(target) == {}


def test_main_an_estimates_record_without_a_table_is_refused(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path, init=False)
    _write(source, "docs/team/estimates.md", "# Estimates\n\nNothing yet.\n")
    git(source, "init")
    git(source, "add", "-A")
    git(source, "commit", "-m", "sample")

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert re.fullmatch(r"copy_core: cannot mark the estimates record \S*estimates\.md: .+\n", err)
    assert tree(target) == {}


def test_main_a_map_without_a_keys_table_exits_2(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path, map_text=MAP.replace("## Keys", "## Other"))

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert re.fullmatch(r"copy_core: cannot read the map .*STRUCTURE\.md: no keys table\n", err)


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads any file")
def test_main_an_unreadable_map_exits_2_with_the_system_reason(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path)
    (source / "STRUCTURE.md").chmod(0)

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert re.fullmatch(r"copy_core: cannot read the map .*STRUCTURE\.md: Permission denied\n", err)


def test_main_a_source_that_is_not_a_git_work_tree_exits_2(
    tmp_path: Path, target: Path, run_main: Runner
) -> None:
    source = make_source(tmp_path, init=False)

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert re.fullmatch(
        re.escape(f"copy_core: {source} is not a git work tree (git: ") + r"fatal: [^\n]+\)\n", err
    )
    assert tree(target) == {}


def test_main_no_git_on_the_path_exits_2(
    tmp_path: Path, target: Path, run_main: Runner, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = make_source(tmp_path)
    empty = tmp_path / "empty-bin"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))

    code, out, err = run_main(source, str(target))

    assert (code, out) == (2, "")
    assert err == "copy_core: git is not on the path\n"


def test_main_a_missing_target_argument_is_an_argparse_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exited:
        copy_core.main([])

    assert exited.value.code == 2
    assert "usage: copy_core.py [-h] [--force] TARGET" in capsys.readouterr().err


def test_the_script_runs_as_a_command(tmp_path: Path) -> None:
    missing = tmp_path / "nope"

    done = subprocess.run(
        [sys.executable, str(Path(copy_core.__file__)), str(missing)],
        capture_output=True,
        text=True,
        env={**os.environ},
        check=False,
    )

    assert done.returncode == 2
    assert done.stdout == ""
    assert done.stderr == f"copy_core: target {missing} does not exist\n"
