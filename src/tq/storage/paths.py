"""Persistence layer: where the data directory is and which locations are refused.

The data directory follows the XDG convention: ``$XDG_DATA_HOME/tq`` when that
variable holds an absolute path, otherwise ``~/.local/share/tq``. Locations
under ``/mnt`` are refused: under WSL that is where Windows drives are mounted,
and their file locking is not reliable enough for SQLite.
"""

import os
import stat
from pathlib import Path

from tq.domain.errors import TqError
from tq.domain.settings import Settings
from tq.storage.environment import Environment
from tq.storage.failures import DataFolderNotCreatedError, DataFolderNotOpenedError

_WINDOWS_MOUNTS = Path("/mnt")
_MOUNT_ADVICE = (
    "where Windows drives are mounted and SQLite file locking is unreliable. Set "
    "XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share."
)


class DataDirectoryError(TqError):
    """The data directory is in a location where the database would not be safe."""


def data_folder(environment: Environment, folder: str) -> Path:
    """Name the data directory's path by storage's own rule: no check, nothing created.

    Args:
        environment: The environment variables, which say where the data home is.
        folder: The configured name of the data directory.

    Returns:
        The path, which may not exist or may be a location ``data_directory`` refuses.
    """
    return environment.data_home() / folder


def _checked_directory(environment: Environment, folder: str) -> Path:
    """Return the data directory's path, refusing ``/mnt`` or a folder that cannot be opened.

    Creates nothing.
    """
    directory = data_folder(environment, folder)
    if _is_under_windows_mounts(directory):
        raise DataDirectoryError(f"The data location {directory} is under /mnt, {_MOUNT_ADVICE}")
    resolved = directory.resolve()
    if _is_under_windows_mounts(resolved):
        raise DataDirectoryError(
            f"The data location {directory} leads to {resolved}, which is under /mnt, "
            f"{_MOUNT_ADVICE}"
        )
    try:
        is_folder = stat.S_ISDIR(os.stat(directory).st_mode)
    except PermissionError:  # a folder above it cannot be searched
        raise DataFolderNotOpenedError(directory) from None
    except OSError:
        # Missing, or a file in the way: data_directory creates or refuses it,
        # database_location leaves it.
        is_folder = False
    if is_folder and not os.access(directory, os.X_OK):
        raise DataFolderNotOpenedError(directory)
    return directory


def database_location(environment: Environment, settings: Settings) -> Path:
    """Return the path of the task database file, creating nothing.

    Args:
        environment: The environment variables, which say where the data home is.
        settings: The configured names of the data directory and the database file.

    Returns:
        The path of the database file. Neither it nor its folder need exist.

    Raises:
        DataDirectoryError: If the data directory is, or leads through a symbolic
            link to, a location under ``/mnt``.
        DataFolderNotOpenedError: If this user may not open the data directory, or may
            not search a folder above it.
    """
    return _checked_directory(environment, settings.data_directory) / settings.database_file


def data_directory(environment: Environment, folder: str) -> Path:
    """Find the data directory, creating it if it does not exist yet.

    Args:
        environment: The environment variables, which say where the data home is.
        folder: The configured name of the data directory.

    Returns:
        The absolute path of the existing data directory.

    Raises:
        DataDirectoryError: If the directory is, or leads through a symbolic
            link to, a location under ``/mnt``. Nothing is created in that case.
        DataFolderNotOpenedError: If this user may not open the data directory, or may
            not search a folder above it.
        DataFolderNotCreatedError: If the directory does not exist and cannot be
            created, for example because its parent may not be written.
    """
    directory = _checked_directory(environment, folder)
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except PermissionError as error:
        reason = "you may not write to the folder that would contain it"
        raise DataFolderNotCreatedError(directory, reason) from error
    except OSError as error:  # a file in the way, a full disk: say what the system said
        raise DataFolderNotCreatedError(directory, error.strerror or str(error)) from error
    return directory


def database_path(environment: Environment, settings: Settings) -> Path:
    """Return the path of the task database file, creating its directory if needed.

    Args:
        environment: The environment variables, which say where the data home is.
        settings: The configured names of the data directory and the database file.

    Returns:
        The path of the database file inside the data directory. The file itself
        may not exist yet.

    Raises:
        DataDirectoryError: Under the same conditions as ``data_directory``.
        DataFolderNotCreatedError: Under the same conditions as ``data_directory``.
        DataFolderNotOpenedError: Under the same conditions as ``data_directory``.
    """
    return data_directory(environment, settings.data_directory) / settings.database_file


def _is_under_windows_mounts(path: Path) -> bool:
    """Tell whether ``path`` is ``/mnt`` or inside it."""
    return path == _WINDOWS_MOUNTS or _WINDOWS_MOUNTS in path.parents
