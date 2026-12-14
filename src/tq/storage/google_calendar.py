"""Storage layer: creating tq's calendar and checking that it is still there."""

import urllib.parse

from tq.storage.calendar_failures import CalendarIdMissingError, google_error
from tq.storage.google_http import GoogleHttp

CALENDAR_API = "https://www.googleapis.com/calendar/v3"


class GoogleCalendar:
    """The calendar calls of the connect."""

    def __init__(self, http: GoogleHttp, api: str | None = None) -> None:
        """Keep the client and the API address.

        Args:
            http: The HTTP client.
            api: The API address; ``None`` takes ``CALENDAR_API``.
        """
        self._http = http
        self._api = CALENDAR_API if api is None else api

    def create(self, access_token: str, name: str, description: str) -> str:
        """Create a calendar.

        Args:
            access_token: The access token of the sign-in.
            name: The calendar's name.
            description: The calendar's description.

        Returns:
            The new calendar's ID.

        Raises:
            CalendarError: Google refused or could not be reached.
        """
        reply = self._http.request_json(
            "POST",
            self._api + "/calendars",
            access_token,
            {"summary": name, "description": description},
        )
        if reply.status != 200:
            raise google_error(reply.status, reply.body, self._http.program) from None
        calendar_id = reply.body.get("id")
        if not isinstance(calendar_id, str) or not calendar_id.strip():
            raise CalendarIdMissingError(self._http.program) from None
        return calendar_id

    def reachable(self, access_token: str, calendar_id: str) -> bool:
        """Check the calendar with an events listing of at most one.

        Args:
            access_token: The access token of the sign-in.
            calendar_id: The calendar's ID, from the credentials file.

        Returns:
            ``True`` when it answers, ``False`` when it is gone (404).

        Raises:
            CalendarError: Any other failure.
        """
        quoted_id = urllib.parse.quote(calendar_id, safe="")
        url = f"{self._api}/calendars/{quoted_id}/events?maxResults=1"
        reply = self._http.request_json("GET", url, access_token, None)
        if reply.status == 200:
            return True
        if reply.status == 404:
            return False
        raise google_error(reply.status, reply.body, self._http.program) from None
