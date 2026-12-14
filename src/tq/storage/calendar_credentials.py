"""Storage layer: the owner-only file that holds tq's Google sign-in (ADR-47 rule 4)."""

import contextlib
import errno
import json
import os
import stat
from dataclasses import dataclass
from pathlib import Path

from tq.domain.calendar_client import OAuthClient
from tq.domain.calendar_errors import CalendarError, CalendarHint
from tq.domain.settings import Settings
from tq.storage.calendar_failures import os_reason
from tq.storage.calendar_random import random_text
from tq.storage.environment import Environment
from tq.storage.paths import data_directory


class CredentialsFileError(CalendarError):
    """The credentials file cannot be trusted, read or written."""

    def __init__(self, path: Path, reason: str, hint: CalendarHint | None = None) -> None:
        """Build the cause from the file's path and what is wrong with it.

        Args:
            path: The credentials file.
            reason: What follows the path in the sentence, ending with a full stop. It never
                holds a token, a secret or file content.
            hint: The hint that follows the cause, or ``None``.
        """
        super().__init__(f"The Google Calendar credentials file {path} {reason}", hint)


class CredentialsDamagedError(CredentialsFileError):
    """The credentials file holds text that is not the expected JSON."""

    def __init__(self, path: Path) -> None:
        """Build the cause.

        Args:
            path: The credentials file.
        """
        super().__init__(path, "is damaged.", "set_up_again")


@dataclass(frozen=True)
class Credentials:
    """What tq keeps of its Google sign-in.

    Attributes:
        client: The OAuth client.
        refresh_token: The refresh token, or ``None`` after a disconnect.
        calendar_id: The ID of tq's calendar, or ``None`` after a disconnect.
    """

    client: OAuthClient
    refresh_token: str | None
    calendar_id: str | None


class CredentialsStore:
    """The credentials file: created owner-only, replaced whole, read only when trusted."""

    def __init__(self, path: Path, owner_id: int) -> None:
        """Keep where the file is and which user must own it.

        Args:
            path: The credentials file.
            owner_id: The user ID that must own the file.
        """
        self._path = path
        self._owner_id = owner_id

    def read(self) -> Credentials | None:
        """Read the credentials.

        Returns:
            The credentials, or ``None`` when there is no file.

        Raises:
            CredentialsFileError: If the file is a symbolic link, is another user's, can be
                reached by group or others, cannot be read, or is damaged.
        """
        try:
            fd = os.open(self._path, os.O_RDONLY | os.O_NOFOLLOW)
        except OSError as error:
            if error.errno == errno.ENOENT:
                return None
            symbolic_link = error.errno == errno.ELOOP
            reason = (
                "is refused: it is a symbolic link."
                if symbolic_link
                else f"cannot be read: {os_reason(error)}."
            )
            raise CredentialsFileError(self._path, reason) from None
        try:
            with os.fdopen(fd, "rb") as file:
                self._check_trust(os.fstat(file.fileno()))
                data = file.read()
        except OSError as error:
            raise CredentialsFileError(self._path, f"cannot be read: {os_reason(error)}.") from None
        return self._parse(data)

    def write(self, credentials: Credentials) -> None:
        """Replace the file whole, through a synced temporary file in the same folder.

        Args:
            credentials: What to keep.

        Raises:
            CredentialsFileError: If the file cannot be written.
        """
        suffix = (
            random_text().encode().hex()[:16]
        )  # 16 hex digits (48 random bits) from calendar_random
        temporary = self._path.with_name(f"{self._path.name}.{suffix}.tmp")
        text = json.dumps(
            {
                "client": {
                    "client_id": credentials.client.client_id,
                    "client_secret": credentials.client.client_secret,
                },
                "refresh_token": credentials.refresh_token,
                "calendar_id": credentials.calendar_id,
            }
        )
        created = False  # only a file this write created may be removed
        try:
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            created = True
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                file.write(text)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, self._path)
        except OSError as error:
            raise CredentialsFileError(
                self._path, f"cannot be written: {os_reason(error)}."
            ) from None
        finally:
            if created:
                with contextlib.suppress(FileNotFoundError):
                    temporary.unlink()

    def _check_trust(self, status: os.stat_result) -> None:
        """Refuse a file of another owner, or one that group or others can reach."""
        if status.st_uid != self._owner_id:
            raise CredentialsFileError(self._path, "is refused: it belongs to another user.")
        if stat.S_IMODE(status.st_mode) & 0o077:
            raise CredentialsFileError(
                self._path,
                f"is refused: group or others have access to it (run: chmod 600 {self._path}).",
            )

    def _parse(self, data: bytes) -> Credentials:
        """Turn the file's bytes into credentials, or call the file damaged."""
        try:
            parsed = json.loads(data)
            client = parsed["client"]
            refresh_token = parsed.get("refresh_token")
            calendar_id = parsed.get("calendar_id")
            fields = (client["client_id"], client["client_secret"])
            kept = (refresh_token, calendar_id)
            valid = all(isinstance(value, str) for value in fields) and all(
                value is None or isinstance(value, str) for value in kept
            )
        except (ValueError, KeyError, TypeError, AttributeError):
            valid = False
        if not valid:
            raise CredentialsDamagedError(self._path)
        return Credentials(OAuthClient(*fields), refresh_token, calendar_id)


def credentials_store(settings: Settings) -> CredentialsStore:
    """Build the store of the credentials file in the data folder.

    Args:
        settings: The configured names of the data folder and the credentials file.

    Returns:
        A store that expects the running user as the file's owner.

    Raises:
        TqError: If the data folder is under ``/mnt`` or cannot be opened or created.
    """
    folder = data_directory(Environment.of_this_process(), settings.data_directory)
    return CredentialsStore(folder / settings.calendar_credentials_file, os.getuid())
