"""Presentation layer: the argparse parser every command is built with (program-help)."""

import argparse
import ast
import re
import sys
from typing import Any, NoReturn

from tq.domain.quoting import escaped, quoted

_IGNORED_ARGUMENT = re.compile(r"^(argument \S+: ignored explicit argument )(.+)$")


class CommandParser(argparse.ArgumentParser):
    """An argparse parser whose usage errors repeat typed words safely (program-help).

    Attributes:
        error_hint: Lines printed after the error line of a usage error, or None.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Build the parser as ``argparse.ArgumentParser`` does, with no hint."""
        super().__init__(*args, **kwargs)
        self.error_hint: str | None = None

    def error(self, message: str) -> NoReturn:
        """Print the usage and ``<prog>: error: <message>``, then error_hint, and exit 2.

        argparse's ``ignored explicit argument <repr>`` gets its value quoted with
        ``quoted``; then every control character left in the message is written as an
        escape, so typed words cannot reach the terminal raw. The hint is added as it is.

        Args:
            message: What argparse found wrong.
        """
        found = _IGNORED_ARGUMENT.match(message)
        if found:
            message = found.group(1) + quoted(ast.literal_eval(found.group(2)))
        self.print_usage(sys.stderr)
        text = f"{self.prog}: error: {escaped(message)}\n"
        if self.error_hint is not None:
            text += f"{self.error_hint}\n"
        self.exit(2, text)
