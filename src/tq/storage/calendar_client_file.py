"""Storage layer: reading the OAuth client file downloaded from Google."""

import contextlib
import errno
import json
import os
import stat

from tq.domain.calendar_client import OAuthClient, check_client_object
from tq.domain.calendar_errors import ClientFileError
from tq.storage.calendar_failures import os_reason


def read_client_file(path: str, max_bytes: int) -> OAuthClient:
    """Read a Google client file and keep only the client ID and secret.

    The file is opened without following a symbolic link and without blocking, so a FIFO is
    refused instead of waiting. The mode and owner of the download are not checked.

    Args:
        path: The path the user typed.
        max_bytes: The most bytes the file may hold.

    Returns:
        The client's ID and secret.

    Raises:
        ClientFileError: If the file cannot be read, is not a regular file, is too large, or
            is not a Desktop client's file. The message never holds the path or the content.
    """
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise ClientFileError(
                "The client file is a symbolic link; give the downloaded file itself."
            ) from None
        raise ClientFileError(f"The client file cannot be read: {os_reason(error)}.") from None
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ClientFileError(
                "The client file is not a regular file; give the downloaded file itself."
            )
        data = os.read(fd, max_bytes + 1)
    except OSError as error:
        raise ClientFileError(f"The client file cannot be read: {os_reason(error)}.") from None
    finally:
        os.close(fd)
    parsed: object = None  # None makes the check answer "not a Google client file"
    if len(data) <= max_bytes:
        with contextlib.suppress(ValueError):  # includes bytes that are not UTF-8
            parsed = json.loads(data)
    return check_client_object(parsed)
