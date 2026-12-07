"""Copy the team core into another project and write that project's skeletons (ADR-41).

``copy_core`` reads everything it will write, checks every refusal and every conflicting
path, and only then writes. Locations come from the map's keys and fixed names.
"""

import os
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path, PurePosixPath

from team_lib import estimates, repo_map, skeletons
from team_lib.core_target import CopyRefused, check_in_the_way, check_target, write_files

__all__ = ["CopyRefused", "CopyResult", "copy_core"]

GIT_TIMEOUT = 60  # seconds for one git command
GIT_LOCATION_VARIABLES = ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE")
REQUIRED_KEYS = ("team core", "run records", "team folder", "domain skills", "estimates record")


@dataclass
class CopyResult:
    copied: int  # the team core files written (ADR-41 rule 5.1)
    written: int  # every other file written (rules 5.2 to 5.6)
    replaced: list[str]  # relative paths replaced under --force, in the order written
    warnings: list[str]  # the warning lines as printed, "copy_core: warning: ..."


def _git(source: Path, *args: str) -> str:
    # A GIT_DIR in the environment would point git at another repository than ``source``.
    env = {k: v for k, v in os.environ.items() if k not in GIT_LOCATION_VARIABLES}
    try:
        done = subprocess.run(
            ["git", "-C", str(source), *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT,
            env=env,
        )
    except FileNotFoundError as error:
        raise CopyRefused("git is not on the path") from error
    except subprocess.TimeoutExpired as error:
        raise CopyRefused(f"git did not answer within {GIT_TIMEOUT} s in {source}") from error
    if done.returncode != 0:
        first = next(iter(done.stderr.splitlines()), "")
        raise CopyRefused(f"{source} is not a git work tree (git: {first})")
    return done.stdout


def _tracked(source: Path, paths: list[str]) -> list[str]:
    """The files git tracks under ``paths``, relative to ``source``."""
    out = _git(source, "ls-files", "-z", "--", *paths)
    return [name for name in out.split("\0") if name]


def _tracked_directly_in(source: Path, folder: str) -> list[str]:
    """The files git tracks in ``folder`` itself, not in its subfolders."""
    return [rel for rel in _tracked(source, [folder]) if "/" not in rel[len(folder) :]]


def _read(path: Path, what: str) -> bytes:
    try:
        return path.read_bytes()
    except OSError as error:
        raise CopyRefused(f"cannot read {what} {path}: {error.strerror}") from error


def _read_text(path: Path, what: str) -> str:
    return _read(path, what).decode("utf-8")


def _load_map(source: Path) -> tuple[str, dict[str, tuple[str, ...]]]:
    """The map's text and keys; refuses a map that cannot be read or lacks a needed key."""
    path = source / repo_map.MAP_PATH
    text = _read_text(path, "the map")
    try:
        keys = repo_map.map_keys(text)
        if not repo_map.key_table(text):
            raise ValueError("no keys table")
    except ValueError as error:
        raise CopyRefused(f"cannot read the map {path}: {error}") from error
    for name in REQUIRED_KEYS:
        if not keys.get(name):
            raise CopyRefused(f"map key {name} is missing or empty")
    return text, keys


def _folder(value: str) -> str:
    return value.rstrip("/") + "/"


def _mark(path: Path, data: bytes, today: date) -> bytes:
    """The estimates record's content with the copy boundary row added (rule 5.6)."""
    try:
        return estimates.append_boundary(data.decode("utf-8"), today).encode("utf-8")
    except ValueError as error:
        raise CopyRefused(f"cannot mark the estimates record {path}: {error}") from error


def _core_files(
    source: Path, keys: dict[str, tuple[str, ...]], today: date
) -> tuple[dict[str, bytes], list[str]]:
    """The tracked core files with their content, and the tracked core paths' dirty lines."""
    paths = list(keys["team core"])
    marked = keys.get("estimates record", ())
    files: dict[str, bytes] = {}
    for rel in _tracked(source, paths):
        if not (source / rel).is_file():
            continue  # deleted in the working tree: the dirty warning below counts it
        data = _read(source / rel, "the core file")
        if rel in marked:
            data = _mark(source / rel, data, today)
        files[rel] = data
    dirty = _git(source, "status", "--porcelain", "--untracked-files=no", "--", *paths)
    return files, dirty.splitlines()


def _other_files(
    source: Path, keys: dict[str, tuple[str, ...]], structure_text: str, core: list[str]
) -> dict[str, bytes]:
    """The run records, the domain skills README and the two skeletons (rules 5.2 to 5.5)."""
    records = _folder(keys["run records"][0])
    skills = _folder(keys["domain skills"][0])
    profile = _folder(keys["team folder"][0]) + "profile.md"
    others: dict[str, bytes] = {}
    for rel in _tracked_directly_in(source, records):
        text = _read_text(source / rel, "the run record")
        others[rel] = skeletons.empty_record(PurePosixPath(rel).name, text).encode("utf-8")
    readmes = [
        rel
        for rel in _tracked_directly_in(source, skills)
        if PurePosixPath(rel).name.startswith("README")
    ]
    others |= {rel: _read(source / rel, "the domain skills README") for rel in readmes}
    skeleton = skeletons.profile_skeleton(_read_text(source / profile, "the profile"))
    others[profile] = skeleton.encode("utf-8")
    roots = [*keys["team core"], records, skills, _folder(keys["team folder"][0])]
    written = [*core, *others, str(repo_map.MAP_PATH), *roots]
    others[str(repo_map.MAP_PATH)] = skeletons.map_skeleton(structure_text, written).encode("utf-8")
    return others


def copy_core(source: Path, target: Path, force: bool, today: date) -> CopyResult:
    """Copy the core and write the skeletons into ``target``.

    Raises:
        CopyRefused: any refusal of ADR-41 rule 4; nothing is written then.
    """
    check_target(source, target)
    structure_text, keys = _load_map(source)
    core, dirty = _core_files(source, keys, today)
    others = _other_files(source, keys, structure_text, list(core))
    files = core | others
    check_in_the_way(target, list(files))
    existing = [rel for rel in files if (target / rel).exists()]
    if existing and not force:
        raise CopyRefused(
            f"{len(existing)} paths already exist, first {existing[0]}; "
            "nothing was written (use --force to replace them)"
        )
    write_files(target, files)
    warnings: list[str] = []
    if dirty:
        warnings.append(
            f"copy_core: warning: {len(dirty)} core files have uncommitted changes, "
            f"first {dirty[0][3:]}; copied as they are in the working tree"
        )
    return CopyResult(len(core), len(files) - len(core), existing, warnings)
