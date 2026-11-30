"""Application layer: claiming the tasks to remind and showing a desktop notification."""

from collections.abc import Sequence
from datetime import datetime

from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.storage.environment import Environment
from tq.storage.failures import DatabaseBusyError
from tq.storage.paths import database_location
from tq.storage.reminders import claim_due_tasks


def claim_reminders(settings: Settings, now: datetime) -> list[Task]:
    """Claim the tasks to remind now, in the user's task database. Creates nothing.

    A busy database gives an empty list: the check is skipped and the next one tries
    again (ADR-14 rules 4 and 5). ``cli`` may not import storage's errors, so the
    service, which may, decides this.

    Args:
        settings: The configured names and the reminder busy timeout.
        now: The moment of the check. Must be timezone-aware.

    Returns:
        The tasks that came due and were not reminded yet, now marked as reminded.

    Raises:
        DataDirectoryError: If the data directory is under ``/mnt``.
        DatabaseVersionError, NotADatabaseError, DatabaseFailedError, DataNotWritableError: as
            ``claim_due_tasks``.
    """
    path = database_location(Environment.of_this_process(), settings)
    try:
        return claim_due_tasks(path, now, settings)
    except DatabaseBusyError:
        return []


def show_desktop_notification(settings: Settings, title: str, lines: Sequence[str]) -> None:
    """Show one Windows notification with a title and one text line per entry.

    Args:
        settings: The notification timeout.
        title: The notification's title.
        lines: The text, one entry per line.

    Raises:
        DesktopNotificationError: If it could not be shown; its text is the reason.
    """
    # Imported here, not at the top: ``watch --once`` runs at every shell prompt and
    # must not pay for ``subprocess`` and ``xml`` (QS-06).
    from tq.storage.desktop import WindowsToast

    toast = WindowsToast(Environment.of_this_process(), settings.toast_timeout_seconds)
    toast.show(title, lines)
