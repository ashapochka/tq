"""The argument types and the hidden option defaults of ``agent_costs.py``; not a command."""

import argparse
import datetime
import re
from pathlib import Path

from team_lib import records


def hidden_paths() -> dict[str, Path]:
    """Return the files the hidden options name, for tests and for other homes of the records.

    Raises:
        ValueError: there is no repository map, or it lacks a key the paths come from.
    """
    run_home = records.default_records()
    carried_home = records.default_carried()
    root = records.repository()
    return {
        "ledger": run_home / "agent-runs.csv",
        "records": run_home / "work-records.csv",
        "agent-times": run_home / "agent-times.csv",
        "lead-calls": run_home / "lead-calls.csv",
        "prices": carried_home / "prices.json",
        "defects": run_home / "defects.csv",
        "defect-log": root / records.map_path("defect log"),
        "kpis": carried_home / "kpis.md",
        "estimates": carried_home / "estimates.md",
        "plan": root / records.map_path("work plan"),
        "profile": root / "docs/team/profile.md",
    }


def iso_date(text: str) -> str:
    """Accept only a real ``YYYY-MM-DD`` date, because the ledger compares dates as text."""
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError(text)
        datetime.date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a YYYY-MM-DD date: {text}") from None
    return text


def iso_time(text: str) -> datetime.datetime:
    """Accept only an ISO 8601 time with a zone, so that G1 and G2 mean one instant."""
    refusal = argparse.ArgumentTypeError(f"not an ISO time with a zone: {text}")
    try:
        moment = datetime.datetime.fromisoformat(text)
    except ValueError:
        raise refusal from None
    if moment.tzinfo is None:
        raise refusal
    return moment


def read_g1_g2(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Turn the texts of ``--g1`` and ``--g2`` into times; a G1 after G2 is a usage error."""
    given = {"g1": args.g1, "g2": args.g2}
    for name, text in given.items():
        if text is not None:
            try:
                setattr(args, name, iso_time(text))
            except argparse.ArgumentTypeError as error:
                parser.error(f"argument --{name}: {error}")
    if args.g1 is not None and args.g2 is not None and args.g1 > args.g2:
        parser.error(f"--g1 {given['g1']} is after G2 {given['g2']}")
