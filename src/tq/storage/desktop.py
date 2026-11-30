"""Persistence layer: showing a Windows notification from WSL through ``powershell.exe``.

Launching a program and looking it up on ``PATH`` touch the surroundings, so they live
here (ADR-04, ADR-22). No title is ever PowerShell code: the script is a constant sent
as ``-EncodedCommand``, and the title travels as base64 XML on standard input.
"""

import base64
import shutil
import subprocess
import xml.etree.ElementTree as ET
from collections.abc import Sequence

from tq.domain.errors import TqError
from tq.storage.environment import Environment

_PROGRAM = "powershell.exe"

# PowerShell's own application ID, so Windows accepts the notification without an install.
_APP_ID = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"

_WINRT = "ContentType = WindowsRuntime"
_SCRIPT = "\n".join(
    [
        "$raw = [Console]::In.ReadToEnd()",
        "$xml = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($raw))",
        f"$null = [Windows.UI.Notifications.ToastNotificationManager, "
        f"Windows.UI.Notifications, {_WINRT}]",
        f"$null = [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, {_WINRT}]",
        "$document = New-Object Windows.Data.Xml.Dom.XmlDocument",
        "$document.LoadXml($xml)",
        "$toast = New-Object Windows.UI.Notifications.ToastNotification $document",
        "[Windows.UI.Notifications.ToastNotificationManager]"
        f"::CreateToastNotifier('{_APP_ID}').Show($toast)",
    ]
)
_ENCODED_SCRIPT = base64.b64encode(_SCRIPT.encode("utf-16-le")).decode("ascii")


class DesktopNotificationError(TqError):
    """A Windows notification could not be shown. The message is the reason only."""


class WindowsToast:
    """Shows Windows notifications from WSL through Windows PowerShell."""

    def __init__(self, environment: Environment, timeout_seconds: float) -> None:
        """Keep the environment (for ``PATH``) and the time one notification may take.

        Args:
            environment: The environment variables, which say where to look for the program.
            timeout_seconds: How long to wait for ``powershell.exe`` to finish.
        """
        self._environment = environment
        self._timeout_seconds = timeout_seconds

    def show(self, title: str, lines: Sequence[str]) -> None:
        """Show one notification: the title, then the lines as its text.

        Args:
            title: The first line, in bold.
            lines: The text, one entry per line.

        Raises:
            DesktopNotificationError: If ``powershell.exe`` is not found, cannot be
                started, does not finish in time or ends with a non-zero status.
        """
        program = shutil.which(_PROGRAM, path=self._environment.search_path())
        if program is None:
            raise DesktopNotificationError(f"{_PROGRAM} was not found")
        command = [program, "-NoProfile", "-NonInteractive", "-EncodedCommand", _ENCODED_SCRIPT]
        try:
            result = subprocess.run(
                command,
                input=_payload(title, lines).encode("ascii"),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=self._timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as error:
            reason = f"{_PROGRAM} did not finish within {self._timeout_seconds:g} seconds"
            raise DesktopNotificationError(reason) from error
        except OSError as error:
            reason = f"{_PROGRAM} could not be started: {error.strerror or error}"
            raise DesktopNotificationError(reason) from error
        if result.returncode != 0:
            raise DesktopNotificationError(f"{_PROGRAM} ended with status {result.returncode}")


def _payload(title: str, lines: Sequence[str]) -> str:
    """Build the toast XML (it stays until dismissed) and return it as ASCII base64."""
    toast = ET.Element("toast", scenario="reminder")
    binding = ET.SubElement(ET.SubElement(toast, "visual"), "binding", template="ToastGeneric")
    ET.SubElement(binding, "text").text = title
    ET.SubElement(binding, "text").text = "\n".join(lines)
    actions = ET.SubElement(toast, "actions")
    ET.SubElement(actions, "action", activationType="system", arguments="dismiss", content="")
    return base64.b64encode(ET.tostring(toast, encoding="utf-8")).decode("ascii")
