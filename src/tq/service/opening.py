"""Application layer: the service on the user's real task database."""

from tq.domain.settings import Settings
from tq.service.tasks import TaskService
from tq.storage.environment import Environment
from tq.storage.paths import database_path
from tq.storage.task_store import TaskStore


def open_task_service(settings: Settings) -> TaskService:
    """Create a service on the user's real task database.

    This is where the default database location is chosen, so that the command
    line layer does not need to know about storage at all.

    Args:
        settings: The configured names, timeout and limits.

    Returns:
        A service on the database in the data directory, created on first use.

    Raises:
        DataDirectoryError: If the data directory is in a refused location.
        DataFolderNotCreatedError: If the data directory cannot be created.
        DataFolderNotOpenedError: If the data directory exists but may not be opened.
        DatabaseDamagedError: If the file is a database whose content is damaged.
        DatabaseIsAFolderError: If a folder stands where the database file should be.
        DataNotWritableError: If this user may not write the data.
        NotADatabaseError: If the file is not a tq database.
        DatabaseBusyError: If another program keeps the database locked.
        DatabaseFailedError: If the file cannot be read or written.
        DatabaseVersionError: If the database was written by a newer ``tq``.
    """
    path = database_path(Environment.of_this_process(), settings)
    return TaskService(TaskStore(path, settings), settings)
