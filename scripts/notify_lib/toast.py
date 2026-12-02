"""The notifier's Windows toast, shown from WSL through ``powershell.exe`` (D4).

It follows the mechanism of the product's own toast (ADR-14) but does not import it: the
team core may not import the product (ADR-17). No title is ever PowerShell code: the script
is a constant sent as ``-EncodedCommand``, and the text travels as base64 XML on stdin.
"""

import base64
import shutil
import subprocess
import xml.etree.ElementTree as ET

from notify_lib.settings import NotifierError

_PROGRAM = "powershell.exe"
_MAX_LINES = 10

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


def _payload(title: str, body: str) -> bytes:
    """Build the toast XML (it stays until dismissed) and return it as ASCII base64."""
    toast = ET.Element("toast", scenario="reminder")
    binding = ET.SubElement(ET.SubElement(toast, "visual"), "binding", template="ToastGeneric")
    ET.SubElement(binding, "text").text = title
    ET.SubElement(binding, "text").text = "\n".join(body.splitlines()[:_MAX_LINES])
    actions = ET.SubElement(toast, "actions")
    ET.SubElement(actions, "action", activationType="system", arguments="dismiss", content="")
    return base64.b64encode(ET.tostring(toast, encoding="utf-8"))


def show_toast(title: str, body: str, search_path: str | None, timeout_seconds: float) -> None:
    """Show one toast: the title, then the first 10 lines of the body.

    Args:
        title: The first line, in bold.
        body: The text under it.
        search_path: Where to look for ``powershell.exe``; None means the ``PATH`` variable.
        timeout_seconds: How long to wait for ``powershell.exe`` to finish.

    Raises:
        NotifierError: If ``powershell.exe`` is not found, cannot be started, does not
            finish in time or ends with a non-zero status.
    """
    program = shutil.which(_PROGRAM, path=search_path)
    if program is None:
        raise NotifierError(f"{_PROGRAM} was not found")
    command = [program, "-NoProfile", "-NonInteractive", "-EncodedCommand", _ENCODED_SCRIPT]
    try:
        result = subprocess.run(
            command,
            input=_payload(title, body),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        reason = f"{_PROGRAM} did not finish within {timeout_seconds:g} seconds"
        raise NotifierError(reason) from None
    except OSError as error:
        raise NotifierError(f"{_PROGRAM} could not be started: {error.strerror or error}") from None
    if result.returncode != 0:
        raise NotifierError(f"{_PROGRAM} ended with status {result.returncode}")
