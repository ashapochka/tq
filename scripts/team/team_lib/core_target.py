"""The target side of a core copy: the refusals about the target and the writing (ADR-41).

``CopyRefused`` is raised for every refusal; ``core_copy`` re-exports it.
"""

from pathlib import Path, PurePosixPath


class CopyRefused(Exception):  # noqa: N818 -- the name is fixed by ADR-41's design (D1)
    """One refusal; str() of it is the whole line after "copy_core: " (no prefix)."""


def check_target(source: Path, target: Path) -> None:
    """Refuse a target that is missing, not a folder, or the source or related to it."""
    if not target.exists():
        raise CopyRefused(f"target {target} does not exist")
    if not target.is_dir():
        raise CopyRefused(f"target {target} is not a folder")
    here, there = source.resolve(), target.resolve()
    if there == here:
        raise CopyRefused(f"target {target} is the source {source}")
    if here in there.parents:
        raise CopyRefused(f"target {target} lies inside the source {source}")
    if there in here.parents:
        raise CopyRefused(f"target {target} holds the source {source}")


def check_in_the_way(target: Path, paths: list[str]) -> None:
    """Refuse the first path whose kind in the target is not the kind the copy needs."""
    for rel in paths:
        if (target / rel).is_dir():
            raise CopyRefused(
                f"{rel} is a folder in the target, where the copy writes a file; "
                "nothing was written"
            )
        for parent in PurePosixPath(rel).parents:
            if (target / parent).is_file():
                raise CopyRefused(
                    f"{parent} is a file in the target, where the copy needs a folder; "
                    "nothing was written"
                )


def write_files(target: Path, files: dict[str, bytes]) -> None:
    """Write each file, creating its folders; a failure names the path and the count written."""
    for done, (rel, data) in enumerate(files.items()):
        try:
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            (target / rel).write_bytes(data)
        except OSError as error:
            raise CopyRefused(
                f"cannot write {rel}: {error.strerror}; {done} files were written before it"
            ) from error
