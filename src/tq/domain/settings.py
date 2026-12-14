"""Domain layer: the values of tq's configuration file, as one frozen value."""

from dataclasses import dataclass
from datetime import time


@dataclass(frozen=True)
class Settings:
    """The values of tq's configuration file, read once at every start.

    Attributes:
        version: The current version of tq.
        command: The command users type, and the name in every message.
        data_directory: The folder inside the XDG data and state homes.
        database_file: The task database file inside that folder.
        busy_timeout_seconds: How long to wait for another program's write lock.
        default_due_time: The time of day of a due date given without one.
        max_ids_per_command: The most task IDs one ``done``, ``rm`` or ``restore`` accepts.
        watch_interval_seconds: How often ``watch`` checks for due tasks.
        reminder_busy_timeout_seconds: How long a reminder check waits for a write lock.
        toast_timeout_seconds: How long ``watch --toast`` waits for a notification.
        trace_variable: The environment variable that switches the command trace on.
        trace_file: The trace file's name inside the state home's folder.
        trace_frames: The most frames a crash's traceback keeps in the trace.
        calendar_credentials_file: The Google Calendar credentials file's name in the data folder.
        calendar_timeout_seconds: How long one request to Google waits.
        calendar_sign_in_seconds: How long ``calendar connect`` waits for the sign-in.
        calendar_max_read_bytes: The most bytes read from the client file, a request head or
            a pasted line.
    """

    version: str
    command: str
    data_directory: str
    database_file: str
    busy_timeout_seconds: float
    default_due_time: time
    max_ids_per_command: int
    watch_interval_seconds: float
    reminder_busy_timeout_seconds: float
    toast_timeout_seconds: float
    trace_variable: str
    trace_file: str
    trace_frames: int
    calendar_credentials_file: str
    calendar_timeout_seconds: int
    calendar_sign_in_seconds: int
    calendar_max_read_bytes: int
