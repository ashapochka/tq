"""The team notifier's command line: send, hook, watch, stop and init (ADR-27, ADR-29).

Errors are one ``notify: <reason>`` line on standard error and status 1; a usage error is
status 2. No output ever holds a value from the settings file.
"""

import argparse
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TextIO

from notify_lib import commands
from notify_lib.settings import NotifierError, config_path, state_folder


def _parser() -> argparse.ArgumentParser:
    """Build the argument parser: one subcommand each, ``send`` with its brief."""
    parser = argparse.ArgumentParser(prog="notify.py", description="The team notifier.")
    sub = parser.add_subparsers(dest="command", required=True)
    send = sub.add_parser("send", help="send a notice, stop the watchdog and pause the check")
    send.add_argument("--title", required=True, help="the notice's title")
    brief = send.add_mutually_exclusive_group(required=True)
    brief.add_argument("--text", help="the brief")
    brief.add_argument("--file", help="a file that holds the brief")
    sub.add_parser("hook", help="send a notice for a Claude Code Notification hook (stdin)")
    sub.add_parser("watch", help="ping the heartbeat while the Claude Code session works")
    sub.add_parser("stop", help="stop the watchdog and pause the check")
    sub.add_parser("init", help="write the settings file's template")
    return parser


def main(
    argv: Sequence[str] | None = None,
    environ: Mapping[str, str] | None = None,
    stdin: TextIO | None = None,
) -> int:
    """Run one subcommand.

    Args:
        argv: The arguments after the program name; the process's own when None.
        environ: The environment variables; the process's own when None.
        stdin: The standard input of ``hook``; the process's own when None.

    Returns:
        The exit status: 0 on success, 1 on a failure.
    """
    args = _parser().parse_args(argv)
    environ = os.environ if environ is None else environ
    stdin = sys.stdin if stdin is None else stdin
    home = Path(environ.get("HOME") or Path.home())
    config = config_path(environ, home)
    state = state_folder(environ, home)
    search_path = environ.get("PATH")
    try:
        if args.command == "send":
            return commands.send(config, state, args.title, args.text, args.file, search_path)
        if args.command == "hook":
            return commands.hook(config, state, stdin, search_path)
        if args.command == "watch":
            return commands.watch(config, state)
        if args.command == "stop":
            return commands.stop(config, state)
        return commands.init(config)
    except NotifierError as error:
        print(f"notify: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
