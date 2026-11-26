"""Persistence layer: where the data directory is and which locations are refused.

The data directory follows the XDG convention: ``$XDG_DATA_HOME/tq`` when that
variable holds an absolute path, otherwise ``~/.local/share/tq``. Locations
under ``/mnt`` are refused: under WSL that is where Windows drives are mounted,
and their file locking is not reliable enough for SQLite.
"""

import os
from pathlib import Path

from tq.domain.errors import TqError
from tq.storage.failures import DataFolderNotCreatedError

DATA_DIRECTORY_NAME = "tq"
"""Name of the folder inside the XDG data home. Kept apart from the command name
so renaming the command never moves the user's data."""

DATABASE_FILE_NAME = "tq.db"

_WINDOWS_MOUNTS = Path("/mnt")


class DataDirectoryError(TqError):
    """The data directory is in a location where the database would not be safe."""


def data_directory() -> Path:
    """Find the data directory, creating it if it does not exist yet.

    Returns:
        The absolute path of the existing data directory.

    Raises:
        DataDirectoryError: If the directory is, or leads through a symbolic
            link to, a location under ``/mnt``. Nothing is created in that case.
        DataFolderNotCreatedError: If the directory does not exist and cannot be
            created, for example because its parent may not be written.
    """
    directory = _base_directory() / DATA_DIRECTORY_NAME
    if _is_under_windows_mounts(directory) or _is_under_windows_mounts(directory.resolve()):
        raise DataDirectoryError(
            f"The data directory {directory} is under /mnt, where Windows drives are "
            "mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a "
            "folder on the Linux filesystem, such as ~/.local/share."
        )
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except PermissionError as error:
        reason = "you may not write to the folder that would contain it"
        raise DataFolderNotCreatedError(directory, reason) from error
    except OSError as error:  # a file in the way, a full disk: say what the system said
        raise DataFolderNotCreatedError(directory, error.strerror or str(error)) from error
    return directory


def database_path() -> Path:
    """Return the path of the task database file, creating its directory if needed.

    Returns:
        The path of ``tq.db`` inside the data directory. The file itself may not
        exist yet.

    Raises:
        DataDirectoryError: Under the same conditions as ``data_directory``.
        DataFolderNotCreatedError: Under the same conditions as ``data_directory``.
    """
    return data_directory() / DATABASE_FILE_NAME


def _base_directory() -> Path:
    """Return the XDG data home: the environment variable if usable, else the default."""
    configured = os.environ.get("XDG_DATA_HOME", "")
    if configured and Path(configured).is_absolute():
        return Path(configured)
    return Path.home() / ".local" / "share"


def _is_under_windows_mounts(path: Path) -> bool:
    """Tell whether ``path`` is ``/mnt`` or inside it."""
    return path == _WINDOWS_MOUNTS or _WINDOWS_MOUNTS in path.parents
