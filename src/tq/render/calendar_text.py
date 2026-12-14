"""Text of ``tq calendar``: what connect and disconnect say, and the hints after a refusal.

Pure functions that return strings. Part of the presentation layer (see ``tq.render``).
Every text that names the program takes it as ``program``.
"""

from tq.domain.calendar_client import ConnectOutcome, DisconnectOutcome, sign_in_minutes
from tq.domain.calendar_errors import CalendarHint

_PERMISSIONS_PAGE = "https://myaccount.google.com/permissions"


def connect_intro(link: str, program: str) -> list[str]:
    """The lines before the wait: what will be sent, and the sign-in link alone on its line."""
    return [
        f"{program} will later send the titles and due times of your open tasks to a Google "
        f'calendar named "{program}"; edits made there will be overwritten.',
        "Open this link in your browser and sign in:",
        link,
    ]


def connect_prompt(seconds: int) -> str:
    """The prompt while waiting for the sign-in; the limit is in minutes, rounded up."""
    return (
        f"Waiting for the sign-in (up to {sign_in_minutes(seconds)}). If the browser then shows "
        "an error page, paste the address from its address bar here: "
    )


def connect_prompt_again(program: str) -> str:
    """The prompt after a pasted line that is not the address of this sign-in."""
    return (
        f"That is not the address {program} is waiting for; "
        "paste the whole address from the browser's address bar: "
    )


def connect_success(outcome: ConnectOutcome, client_file_given: bool, program: str) -> list[str]:
    """The lines after a successful connect."""
    if not outcome.reconnected:
        lines = [
            f'Connected to Google Calendar: {program} created the calendar "{program}". '
            "No task has been sent yet."
        ]
    elif not outcome.calendar_created:
        lines = [f'Connected to Google Calendar again: {program} kept the calendar "{program}".']
    else:
        lines = [
            f"Connected to Google Calendar: {program} could not reach the calendar it used "
            f"before (deleted, or in another Google account or project), so it created a new "
            f'calendar "{program}". If the old one still exists, you can delete it in Google.'
        ]
    if client_file_given:
        lines.append(f"You can delete the downloaded client file; {program} keeps what it needs.")
    return lines


def disconnect_message(outcome: DisconnectOutcome, program: str) -> list[str]:
    """The lines of ``disconnect``, by what it found."""
    if outcome == "not_connected":
        return [f"{program} is not connected to Google Calendar; nothing to do."]
    first = (
        "Disconnected from Google Calendar."
        if outcome == "revoked"
        else "Disconnected from Google Calendar; the sign-in had already ended."
    )
    return [
        first,
        f'The calendar "{program}" stays in Google with its events; '
        "delete it there to remove the task titles.",
        f"{program} kept your Google client, so {program} calendar connect "
        "needs no client file next time.",
    ]


def calendar_hint(hint: CalendarHint, program: str) -> str:
    """The sentence a refusal ends with, which names the command to run next."""
    connect = f"{program} calendar connect"
    hints: dict[CalendarHint, str] = {
        "give_client_file": (
            "Give the client file you downloaded from the Google Cloud console: "
            f"{connect} --client-file <path>."
        ),
        "again": f"Run {connect} again.",
        "again_allow": f"Run {connect} again and allow access to the calendar.",
        "again_paste": f"Run {connect} again and paste the address of this sign-in.",
        "again_later": f"Run {connect} again later.",
        "check_connection": f"Check the connection and run {connect} again.",
        "enable_api": f"Enable it in the console, then run {connect} again.",
        "set_up_again": (
            f"Run {connect} --client-file <path to the downloaded client file> to set it up again."
        ),
        "try_later": (f"Try again later, or remove {program}'s access at {_PERMISSIONS_PAGE}."),
    }
    return hints[hint]
