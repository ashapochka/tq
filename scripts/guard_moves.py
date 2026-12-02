"""Which moves and deletes a maker may run in its own lane (ADR-19, B-43).

A maker may move and delete its own files, never anything else. Three command forms are
allowed, and only these:

* ``git mv <src> <dst>``, with no options;
* ``git rm [-q] [-r] [-f] [--] <path>...``;
* ``rm <path>...``, with no options, for an untracked file.

Every path must be inside one of the lane's roots by the same rule as the maker's writes:
its real path (symbolic links followed) is inside a root, is not the root itself, is neither
a protected script nor a folder that holds one, and does not take a standard-library
module's name in ``scripts/``. A relative path is read from the project directory. A path
with a glob character is refused, because bash or git would expand it after this check.
The caller has already refused shell operators.
"""

from __future__ import annotations

import sys
from pathlib import Path

GIT_RM_FLAGS = frozenset({"-q", "-r", "-f"})
GLOB_CHARACTERS = frozenset("*?[]\\")
SCRIPTS_ROOT = "scripts"


def shadows_standard_library(target: Path, project: Path) -> bool:
    """True if ``target`` would replace a standard-library module for the scripts.

    The guard and gate scripts run with ``scripts/`` first on ``sys.path``, so a file
    ``scripts/hashlib.py`` or a folder ``scripts/json/`` would be imported instead of the
    real module in the Lead's own runs. The name's stem counts, whatever follows its first
    dot: ``scripts/json.py``, ``scripts/json.pyc``,
    ``scripts/json.cpython-311-x86_64-linux-gnu.so`` and a folder ``scripts/json/`` are all
    refused, since Python imports each of them as ``json``.
    """
    scripts = (project / SCRIPTS_ROOT).resolve()
    if not target.is_relative_to(scripts) or target == scripts:
        return False
    first = target.relative_to(scripts).parts[0]
    return first.split(".", 1)[0] in sys.stdlib_module_names


def shadows_a_script(target: Path, project: Path) -> bool:
    """True if ``target`` would replace one of the scripts for the others (ADR-31).

    Python prefers a package folder, or an extension module, over a module of the same
    name, so ``scripts/guard_makers/__init__.py`` or ``scripts/lane_ops.cpython-*.so``
    would be imported instead of ``scripts/guard_makers.py`` or ``scripts/lane_ops.py``.
    A target whose first part under ``scripts/``, cut at its first dot, is the stem of an
    existing ``scripts/<stem>.py`` is refused, unless it is that file itself.
    """
    scripts = (project / SCRIPTS_ROOT).resolve()
    if not target.is_relative_to(scripts) or target == scripts:
        return False
    stem = target.relative_to(scripts).parts[0].split(".", 1)[0]
    script = scripts / f"{stem}.py"
    return script.is_file() and target != script


def shadows_a_module(target: Path, project: Path) -> bool:
    """True if ``target`` shadows a standard-library module or one of the scripts."""
    return shadows_standard_library(target, project) or shadows_a_script(target, project)


def move_allowed(
    words: list[str], project: Path, roots: tuple[str, ...], protected: tuple[str, ...]
) -> bool:
    """Say whether ``words`` is an allowed move or delete inside the lane.

    Args:
        words: The command, split into words.
        project: The project directory.
        roots: The lane's roots, relative to the project.
        protected: Scripts inside the roots that the maker may not touch.
    """
    paths = _paths(words)
    return bool(paths) and all(path_in_lane(path, project, roots, protected) for path in paths)


def _paths(words: list[str]) -> list[str]:
    """The paths a move or delete names, or ``[]`` when its form is not allowed."""
    if words[:2] == ["git", "mv"]:
        rest = words[2:]
        return rest if len(rest) == 2 and not any(w.startswith("-") for w in rest) else []
    if words[:2] == ["git", "rm"]:
        return _git_rm_paths(words[2:])
    if words[:1] == ["rm"]:
        rest = words[1:]
        return [] if any(w.startswith("-") for w in rest) else rest
    return []


def _git_rm_paths(words: list[str]) -> list[str]:
    """The paths of ``git rm``'s arguments, or ``[]`` when an option is not allowed."""
    paths: list[str] = []
    for index, word in enumerate(words):
        if word == "--":
            return paths + words[index + 1 :]
        if word.startswith("-"):
            if word not in GIT_RM_FLAGS:
                return []
        else:
            paths.append(word)
    return paths


def path_in_lane(
    path: str, project: Path, roots: tuple[str, ...], protected: tuple[str, ...]
) -> bool:
    """True if a maker may move, delete or let ruff rewrite ``path`` (design D4).

    ``path`` is relative to ``project`` (or absolute). It must have no glob character, be
    strictly inside one of ``roots``, hold no ``protected`` script and not shadow a
    standard-library module or one of the scripts.
    """
    if GLOB_CHARACTERS & set(path):
        return False
    target = (project / path).resolve()
    if any((project / name).resolve().is_relative_to(target) for name in protected):
        return False
    if shadows_a_module(target, project):
        return False
    for root in roots:
        allowed = (project / root).resolve()
        if target.is_relative_to(allowed) and target != allowed:
            return True
    return False
