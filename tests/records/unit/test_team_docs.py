"""Checks the agent team's files: agent frontmatter, the roster, prices and logs.

Claude Code silently ignores a frontmatter key it does not know, so a typo such
as ``efffort`` would leave an agent on the wrong effort with no error. The
roster in ``docs/team/roster.md`` is the one place that states each agent's
default model and effort; these tests keep it equal to the agent files and
enforce the tier guardrails. Like ``test_arch_docs.py``, this file holds the
checkers, tests of the checkers on small samples, and tests of the repository.
"""

import json
import re
from datetime import date
from pathlib import Path

import pytest

from support.lessons_checks import FIELDS_MESSAGE, last_retro_number, lessons_problems
from support.team_files import (
    AGENTS,
    ROOT,
    frontmatter,
    lifecycle_text,
    phase_file_names,
    phase_files_section,
    skills_read_by_path,
)

COMMANDS = ROOT / ".claude" / "commands"
SKILL = ROOT / ".claude" / "skills" / "change-lifecycle" / "SKILL.md"
TEAM = ROOT / "docs" / "team"
RUNS = ROOT / "records" / "team"

# Documented subagent frontmatter fields (code.claude.com/docs/en/sub-agents, 2026-11-26).
KNOWN_KEYS = {
    "name", "description", "tools", "disallowedTools", "model", "effort",
    "permissionMode", "maxTurns", "autoCompactWindow", "skills", "mcpServers",
    "hooks", "memory", "background", "omitClaudeMd", "isolation", "color",
    "initialPrompt", "experimental",
}  # fmt: skip
QA_ENGINEER = "qa-engineer"
TIERS = ("haiku", "sonnet", "opus", "fable")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
KINDS = ("checker", "maker")
PRICE_KEYS = ("input", "output", "cache_read", "cache_write_5m", "cache_write_1h")
LEDGER_HEADER = (
    "run_id,date,change,agent,model,effort,messages,input,cache_write_5m,"
    "cache_write_1h,cache_read,output,web_searches,cost_usd"
)
PREFIX = "[<change-name>]"
ROSTER_ROW = re.compile(
    r"^\| `(?P<agent>[a-z-]+)` \| (?P<kind>\w+) \| (?P<model>\w+) \| (?P<effort>\w+) \| .+ \|$"
)
RETRO_HEADING = re.compile(r"^## R-\d{2} \d{4}-\d{2}-\d{2} \| changes: .+ \| rows: \d+$")
AGENT_MENTION = re.compile(r"`([a-z][a-z-]+)` (?:agent|subagent)")


def agent_problems(name: str, text: str) -> list[str]:
    """Return what is wrong with one agent file's frontmatter."""
    keys = frontmatter(text)
    if not keys:
        return [f"{name}: no frontmatter"]
    problems = [f"{name}: unknown key '{key}'" for key in sorted(set(keys) - KNOWN_KEYS)]
    if keys.get("model") not in TIERS:
        problems.append(f"{name}: model must be one of {TIERS}, got {keys.get('model')!r}")
    if keys.get("effort") not in EFFORTS:
        problems.append(f"{name}: effort must be one of {EFFORTS}, got {keys.get('effort')!r}")
    return problems


def roster_rows(text: str) -> dict[str, dict[str, str]]:
    """Return the tier table of the roster: agent name to kind, model and effort.

    Only rows under the ``## Tiers`` heading count, so a row pasted into another table
    is not read as a tier.
    """
    rows: dict[str, dict[str, str]] = {}
    section = text.split("## Tiers", 1)[-1].split("\n## ", 1)[0] if "## Tiers" in text else ""
    for line in section.splitlines():
        match = ROSTER_ROW.match(line)
        if match:
            rows[match["agent"]] = {k: match[k] for k in ("kind", "model", "effort")}
    return rows


def roster_problems(
    rows: dict[str, dict[str, str]], agents: dict[str, dict[str, str]]
) -> list[str]:
    """Compare the roster with the agents' frontmatter and check the guardrails."""
    problems = [
        f"roster lists '{a}' but there is no agent file"
        for a in sorted(rows.keys() - agents.keys())
    ]
    problems += [
        f"agent '{a}' is missing from the roster" for a in sorted(agents.keys() - rows.keys())
    ]
    for name in sorted(rows.keys() & agents.keys()):
        row, keys = rows[name], agents[name]
        for field in ("model", "effort"):
            if row[field] != keys.get(field):
                problems.append(
                    f"{name}: roster {field} {row[field]} != frontmatter {keys.get(field)}"
                )
        if row["kind"] not in KINDS:
            problems.append(f"{name}: kind must be one of {KINDS}")
    problems += [
        f"{n}: no agent may default to fable"
        for n, r in sorted(rows.items())
        if r["model"] == "fable"
    ]
    makers = [
        TIERS.index(r["model"])
        for r in rows.values()
        if r["kind"] == "maker" and r["model"] in TIERS
    ]
    for name, row in sorted(rows.items()):
        if (
            row["kind"] == "checker"
            and name != QA_ENGINEER  # the one user-approved exception (roster Guardrails)
            and row["model"] in TIERS
            and makers
            and TIERS.index(row["model"]) < max(makers)
        ):
            problems.append(f"{name}: a checker's tier is below a maker's")
    return problems


def price_problems(data: object) -> list[str]:
    """Return what is wrong with the price table."""
    if not isinstance(data, dict):
        return ["prices: not an object"]
    problems = [f"prices: missing '{k}'" for k in ("source", "as_of", "models") if not data.get(k)]
    for model, price in sorted((data.get("models") or {}).items()):
        tiers = [price] + ([price["long_prompt"]] if "long_prompt" in price else [])
        for tier in tiers:
            for key in PRICE_KEYS:
                value = tier.get(key)
                if not isinstance(value, int | float) or value < 0:
                    problems.append(f"prices: {model} {key} must be a non-negative number")
        if "long_prompt" in price and not isinstance(price["long_prompt"].get("threshold"), int):
            problems.append(f"prices: {model} long_prompt needs an integer threshold")
    return problems


def mentioned_agents(text: str) -> set[str]:
    """Return the agent names a command or skill refers to as `name` agent."""
    return set(AGENT_MENTION.findall(text))


# --- tests of the checkers on small samples ---------------------------------

GOOD_AGENT = "---\nname: x\ndescription: d\ntools: Read\nmodel: opus\neffort: high\n---\nBody"


def test_a_complete_agent_has_no_problems() -> None:
    assert agent_problems("x", GOOD_AGENT) == []
    assert frontmatter(GOOD_AGENT)["model"] == "opus"


def test_nested_hook_keys_are_not_top_level_keys() -> None:
    text = GOOD_AGENT.replace("effort: high\n", "effort: high\nhooks:\n  PreToolUse:\n    - x\n")
    assert agent_problems("x", text) == []


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (("effort: high", "efffort: high"), "unknown key 'efffort'"),
        (("model: opus", "model: gpt"), "model must be one of"),
        (("effort: high", "effort: extreme"), "effort must be one of"),
        (("tools: Read", "toolz: Read"), "unknown key 'toolz'"),
    ],
)
def test_a_bad_agent_frontmatter_is_reported(change: tuple[str, str], expected: str) -> None:
    problems = agent_problems("x", GOOD_AGENT.replace(*change))
    assert any(expected in p for p in problems), problems


def test_a_file_without_frontmatter_is_reported() -> None:
    assert agent_problems("x", "just text") == ["x: no frontmatter"]


def roster(*rows: str) -> dict[str, dict[str, str]]:
    return roster_rows(
        "## Tiers\n"
        + "\n".join(f"| `{r.split()[0]}` | {' | '.join(r.split()[1:])} | - |" for r in rows)
    )


def test_only_rows_under_the_tiers_heading_are_tiers() -> None:
    row = "| `a` | maker | sonnet | medium | - |"
    assert roster_rows(f"## Skills\n{row}\n\n## Tiers\n\n## Guardrails\n") == {}
    assert roster_rows(f"## Tiers\n{row}\n\n## Guardrails\n{row.replace('`a`', '`b`')}\n") == {
        "a": {"kind": "maker", "model": "sonnet", "effort": "medium"}
    }
    assert roster_rows(row) == {}


def test_a_matching_roster_has_no_problems() -> None:
    rows = roster("a checker opus high", "b maker sonnet medium")
    agents = {
        "a": {"model": "opus", "effort": "high"},
        "b": {"model": "sonnet", "effort": "medium"},
    }
    assert roster_problems(rows, agents) == []


def test_roster_mismatches_are_reported() -> None:
    rows = roster("a checker opus high", "c checker opus high")
    agents = {"a": {"model": "opus", "effort": "medium"}, "b": {"model": "opus", "effort": "high"}}
    problems = "\n".join(roster_problems(rows, agents))
    assert "a: roster effort high != frontmatter medium" in problems
    assert "roster lists 'c'" in problems
    assert "agent 'b' is missing" in problems


def test_the_guardrails_are_enforced() -> None:
    rows = roster(
        "a checker sonnet high", "b maker opus high", "c checker fable high", "d helper opus high"
    )
    agents = {n: {"model": r["model"], "effort": "high"} for n, r in rows.items()}
    problems = "\n".join(roster_problems(rows, agents))
    assert "a: a checker's tier is below a maker's" in problems
    assert "c: no agent may default to fable" in problems
    assert "d: kind must be one of" in problems


def test_the_qa_engineer_alone_may_be_a_checker_below_the_makers() -> None:
    rows = roster("qa-engineer checker haiku high", "b maker sonnet medium")
    agents = {n: {"model": r["model"], "effort": r["effort"]} for n, r in rows.items()}
    assert roster_problems(rows, agents) == []


def test_any_other_haiku_checker_is_below_the_makers() -> None:
    rows = roster(
        "qa-engineer checker haiku high", "other checker haiku high", "b maker sonnet medium"
    )
    agents = {n: {"model": r["model"], "effort": r["effort"]} for n, r in rows.items()}
    assert roster_problems(rows, agents) == ["other: a checker's tier is below a maker's"]


GOOD_PRICES = {
    "source": "s",
    "as_of": "2026-11-26",
    "models": {"m": dict.fromkeys(PRICE_KEYS, 1.0)},
}


def test_good_prices_have_no_problems() -> None:
    assert price_problems(GOOD_PRICES) == []


def test_bad_prices_are_reported() -> None:
    bad = {"source": "s", "models": {"m": {**dict.fromkeys(PRICE_KEYS, 1.0), "output": -1}}}
    bad["models"]["m"]["long_prompt"] = {**dict.fromkeys(PRICE_KEYS, 1.0), "threshold": "x"}
    problems = "\n".join(price_problems(bad))
    assert "missing 'as_of'" in problems
    assert "m output must be a non-negative number" in problems
    assert "long_prompt needs an integer threshold" in problems
    assert price_problems([]) == ["prices: not an object"]


def test_agent_mentions_are_found() -> None:
    assert mentioned_agents("Start the `qa-engineer` agent, then the `x-y` subagent.") == {
        "qa-engineer",
        "x-y",
    }


# --- tests of the repository -------------------------------------------------


def agent_files() -> dict[str, str]:
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(AGENTS.glob("*.md"))}


def test_every_agent_has_valid_frontmatter() -> None:
    problems = [p for name, text in agent_files().items() for p in agent_problems(name, text)]
    assert problems == []


def test_the_roster_matches_the_agents_and_the_guardrails() -> None:
    rows = roster_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    agents = {name: frontmatter(text) for name, text in agent_files().items()}
    assert rows, "roster.md has no tier table"
    assert roster_problems(rows, agents) == []


def test_the_price_table_is_valid() -> None:
    assert price_problems(json.loads((TEAM / "prices.json").read_text(encoding="utf-8"))) == []


def test_the_ledger_has_its_header() -> None:
    lines = (RUNS / "agent-runs.csv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == LEDGER_HEADER


def test_retro_log_headings_have_the_format() -> None:
    lines = (RUNS / "retro-log.md").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "# Team retro log"
    bad = [line for line in lines if line.startswith("## ") and not RETRO_HEADING.match(line)]
    assert bad == []


def entry_points() -> dict[str, str]:
    files = {p.name: p.read_text(encoding="utf-8") for p in sorted(COMMANDS.glob("*.md"))}
    files["SKILL.md"] = lifecycle_text()
    return files


def test_every_agent_named_in_commands_and_the_skill_exists() -> None:
    names = set(agent_files())
    missing = {f: sorted(mentioned_agents(t) - names) for f, t in entry_points().items()}
    assert {f: m for f, m in missing.items() if m} == {}


def test_commands_that_start_agents_ask_for_the_run_prefix() -> None:
    files = {f: t for f, t in entry_points().items() if f != "SKILL.md" and mentioned_agents(t)}
    assert files, "no command starts an agent"
    assert sorted(f for f, t in files.items() if PREFIX not in t) == []


# --- the lifecycle's records ---------------------------------------------------

ARCHIVE = ROOT / "openspec" / "changes" / "archive"
ACCEPTANCE_SECTIONS = (
    "Outcome", "Demo", "Gates", "Reviews", "Findings",
    "Decisions for you", "Team cost", "Tier changes",
)  # fmt: skip
# Archived before the lifecycle existed (ADR-15): they have no acceptance report.
PRE_LIFECYCLE = {
    "2026-11-24-add-task-command", "2026-11-24-task-priority", "2026-11-24-add-backlog",
    "2026-11-24-add-claude-project-guidance", "2026-11-24-add-spec-review-agent",
    "2026-11-24-add-task-list", "2026-11-24-cover-untested-contract",
    "2026-11-24-flexible-due-input",
    "2026-11-24-tighten-spec-contract", "2026-11-25-add-done-and-rm", "2026-11-25-add-qa-engineer",
    "2026-11-25-split-oversized-modules", "2026-11-26-add-architect-agents",
}  # fmt: skip


def acceptance_problems(text: str) -> list[str]:
    """Return the sections an acceptance report is missing, in template order."""
    headings = {line[3:].strip() for line in text.splitlines() if line.startswith("## ")}
    problems = (
        [] if text.startswith("# Acceptance: ") else ["title must be '# Acceptance: <change>'"]
    )
    return problems + [f"missing section '{s}'" for s in ACCEPTANCE_SECTIONS if s not in headings]


def test_a_complete_acceptance_report_has_no_problems() -> None:
    text = "# Acceptance: x\n" + "".join(f"\n## {s}\ntext\n" for s in ACCEPTANCE_SECTIONS)
    assert acceptance_problems(text) == []


def test_an_incomplete_acceptance_report_is_reported() -> None:
    text = "# Accept x\n\n## Outcome\n\n## Gates\n"
    problems = acceptance_problems(text)
    assert problems[0].startswith("title must be")
    assert "missing section 'Demo'" in problems
    assert "missing section 'Outcome'" not in problems


def test_the_pre_lifecycle_list_names_real_archives() -> None:
    assert sorted(PRE_LIFECYCLE - {p.name for p in ARCHIVE.iterdir()}) == []


def test_every_change_archived_under_the_lifecycle_has_an_acceptance_report() -> None:
    problems = {}
    for folder in sorted(
        p for p in ARCHIVE.iterdir() if p.is_dir() and p.name not in PRE_LIFECYCLE
    ):
        report = folder / "acceptance.md"
        text = report.read_text(encoding="utf-8") if report.exists() else ""
        found = acceptance_problems(text) if text else ["no acceptance.md"]
        if found:
            problems[folder.name] = found
    assert problems == {}


def test_the_retro_marker_names_real_archives() -> None:
    names = (RUNS / ".retro").read_text(encoding="utf-8").split()
    archives = {p.name for p in ARCHIVE.iterdir()}
    assert names, ".retro is empty"
    assert sorted(set(names) - archives) == []


# --- the estimates record ---------------------------------------------------------

ESTIMATES_HEADER = (
    "| Change | Archived | Size | Kind | Groups | Files | Estimate USD | Actual USD "
    "| Estimate min | Actual min |"
)
ESTIMATES_SEPARATOR = "|" + "---|" * 10
DASH = chr(0x2013)  # the en dash that means "not recorded"
SIZES = ("small", "medium", "large", DASH)
ESTIMATE_KINDS = ("team", "other", DASH)
NUMBER = re.compile(r"^\d+(?:\.\d+)?$")
RANGE = re.compile(r"^(?P<low>\d+(?:\.\d+)?)-(?P<high>\d+(?:\.\d+)?)$")


def _is_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is not None


def _range_ok(value: str) -> bool:
    found = RANGE.match(value)
    return found is not None and float(found["low"]) <= float(found["high"])


def _estimate_cell_problems(where: str, cells: list[str]) -> list[str]:
    """Check the values of one estimates row whose ten cells are known."""
    _, archived, size, kind, groups, files, est_usd, act_usd, est_min, act_min = cells
    checks = [
        (_is_date(archived), "Archived must be a date"),
        (size in SIZES, f"Size must be small, medium, large or {DASH}"),
        (kind in ESTIMATE_KINDS, f"Kind must be team, other or {DASH}"),
        *[
            (value == DASH or value.isdigit(), f"{name} must be a whole number or {DASH}")
            for name, value in (("Groups", groups), ("Files", files))
        ],
        *[
            (value == DASH or _range_ok(value), f"{name} must be '<a>-<b>' with a <= b, or {DASH}")
            for name, value in (("Estimate USD", est_usd), ("Estimate min", est_min))
        ],
        *[
            (value == DASH or bool(NUMBER.match(value)), f"{name} must be a number or {DASH}")
            for name, value in (("Actual USD", act_usd), ("Actual min", act_min))
        ],
    ]
    return [f"{where}: {message}" for ok, message in checks if not ok]


def _row_problems(cells: list[str], archived: list[str], seen: list[str], last: str) -> list[str]:
    """Say what is wrong with a row's change name and Archived date, given the rows before it.

    ``last`` is the Archived date of the row before ("" for the first row). Same-day rows
    may come in any order, since the change names sort by name, not by when they were archived.
    """
    name, day = cells[0], cells[1]
    problems = []
    if name not in archived:
        problems.append(f"{name}: not an archived change with an acceptance report")
    if name in seen:
        problems.append(f"{name}: appears more than once")
    if _is_date(day) and day != name[:10]:
        problems.append(f"{name}: Archived must equal the date in the change name")
    if _is_date(day) and last and day < last:
        problems.append(f"{name}: Archived date must not be earlier than the row before")
    return problems


def estimates_problems(text: str, archived: list[str]) -> list[str]:
    """Check the estimates record against the archived changes that have an acceptance report.

    Args:
        text: The whole record.
        archived: The names of those changes, in any order.
    """
    lines = text.splitlines()
    problems = []
    if not lines or lines[0] != "# Estimates":
        problems.append("title must be '# Estimates'")
    if ESTIMATES_HEADER not in lines:
        return [*problems, "the header row is not the expected one"]
    start = lines.index(ESTIMATES_HEADER) + 1
    if lines[start : start + 1] != [ESTIMATES_SEPARATOR]:
        problems.append("the header row must be followed by the separator row")
    seen: list[str] = []
    last = ""
    for line in (row for row in lines[start + 1 :] if row.startswith("|")):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 10:
            problems.append(f"row '{line}': must have ten cells, has {len(cells)}")
            continue
        problems += _row_problems(cells, archived, seen, last)
        if cells[0] in archived and cells[0] not in seen:
            seen.append(cells[0])
        if _is_date(cells[1]):
            last = cells[1]
        problems += _estimate_cell_problems(cells[0], cells)
    return problems + [f"{name}: has no row" for name in archived if name not in seen]


SAMPLE_ARCHIVED = ["2026-11-26-a-change", "2026-11-27-b-change"]
GOOD_ESTIMATES = (
    "# Estimates\n\nIntro.\n\n"
    f"{ESTIMATES_HEADER}\n{ESTIMATES_SEPARATOR}\n"
    f"| 2026-11-26-a-change | 2026-11-26 | {DASH} | team | 2 | 7 "
    f"| {DASH} | 8.5 | {DASH} | 90 |\n"
    "| 2026-11-27-b-change | 2026-11-27 | medium | other | 3 | 12 "
    f"| 12-20 | 15.25 | 45-90.5 | {DASH} |\n"
)


def test_a_good_estimates_record_has_no_problems() -> None:
    assert estimates_problems(GOOD_ESTIMATES, SAMPLE_ARCHIVED) == []
    header_only = GOOD_ESTIMATES.split(ESTIMATES_SEPARATOR)[0] + ESTIMATES_SEPARATOR + "\n"
    assert estimates_problems(header_only, []) == []
    equal = GOOD_ESTIMATES.replace("12-20", "20-20")
    assert estimates_problems(equal, SAMPLE_ARCHIVED) == []


BAD_ESTIMATES = [
    (("# Estimates", "# Estimate"), "title must be '# Estimates'"),
    (("| Files |", "| Count |"), "the header row is not the expected one"),
    ((ESTIMATES_SEPARATOR, "|---|---|"), "followed by the separator row"),
    (("| 2 | 7 |", "| 2 |"), "must have ten cells, has 9"),
    (("2026-11-27-b-change | 2026-11-27", "2026-11-28-z-change | 2026-11-27"), "not an archived"),
    (("2026-11-26-a-change | 2026-11-26", "2026-11-27-b-change | 2026-11-26"), "more than once"),
    (("2026-11-26-a-change | 2026-11-26", "2026-11-28-z-change | 2026-11-26"), "not an archived"),
    (("2026-11-26-a-change | 2026-11-26", "2026-11-26 | 2026-11-26"), "not an archived"),
    (("| 2026-11-26 |", "| 26 Nov |"), "a-change: Archived must be a date"),
    (("| 2026-11-26 |", "| 2026-02-30 |"), "a-change: Archived must be a date"),
    ((f"| {DASH} | team |", "| tiny | team |"), "a-change: Size must be"),
    ((f"| {DASH} | team |", f"| {DASH} | both |"), f"a-change: Kind must be team, other or {DASH}"),
    (("| team | 2 | 7 |", "| team | two | 7 |"), "a-change: Groups must be a whole number"),
    (("| team | 2 | 7 |", "| team | 2 | 7.5 |"), "a-change: Files must be a whole number"),
    (("| 12-20 |", "| 20-12 |"), "b-change: Estimate USD must be"),
    (("| 12-20 |", "| 12 |"), "b-change: Estimate USD must be"),
    (("| 45-90.5 |", "| 90-45 |"), "b-change: Estimate min must be"),
    (("| 45-90.5 |", "| 45 to 90 |"), "b-change: Estimate min must be"),
    (("| 8.5 |", "| $8.5 |"), "a-change: Actual USD must be a number"),
    (("| 90 |", "| 1h |"), "a-change: Actual min must be a number"),
]


@pytest.mark.parametrize(("change", "expected"), BAD_ESTIMATES)
def test_each_estimates_rule_has_a_sample_that_breaks_it(
    change: tuple[str, str], expected: str
) -> None:
    assert change[0] in GOOD_ESTIMATES
    problems = estimates_problems(GOOD_ESTIMATES.replace(*change, 1), SAMPLE_ARCHIVED)
    assert any(expected in p for p in problems), problems


@pytest.mark.parametrize(
    ("change", "name"),
    [
        (("| 2026-11-26 |", "| 26 Nov |"), "2026-11-26-a-change"),  # no date before it
        (("| 2026-11-27 |", "| 11 Nov |"), "2026-11-27-b-change"),  # sorts before the row above
    ],
)
def test_a_date_that_is_not_a_date_gives_exactly_one_problem(
    change: tuple[str, str], name: str
) -> None:
    # Boundary guard (D8): each `_is_date(day)` guard in `_row_problems` keeps the other
    # two row rules quiet. Mutation: drop either guard and an extra problem appears.
    problems = estimates_problems(GOOD_ESTIMATES.replace(*change, 1), SAMPLE_ARCHIVED)
    assert problems == [f"{name}: Archived must be a date"]


def test_a_row_with_an_earlier_date_than_the_row_before_is_found() -> None:
    lines = GOOD_ESTIMATES.splitlines()
    swapped = "\n".join([*lines[:-2], lines[-1], lines[-2]]) + "\n"
    problems = estimates_problems(swapped, SAMPLE_ARCHIVED)
    assert problems == [
        "2026-11-26-a-change: Archived date must not be earlier than the row before"
    ]


def test_an_appended_same_day_row_whose_name_sorts_earlier_is_accepted() -> None:
    archived = ["2026-11-27-a-change", "2026-11-27-b-change"]
    text = (
        f"# Estimates\n\n{ESTIMATES_HEADER}\n{ESTIMATES_SEPARATOR}\n"
        f"| 2026-11-27-b-change | 2026-11-27 | {DASH} | team | 2 | 7 "
        f"| {DASH} | 8.5 | {DASH} | 90 |\n"
        f"| 2026-11-27-a-change | 2026-11-27 | {DASH} | team | 2 | 7 "
        f"| {DASH} | 8.5 | {DASH} | 90 |\n"
    )
    assert estimates_problems(text, archived) == []


def test_a_row_whose_archived_date_differs_from_its_name_is_found() -> None:
    changed = GOOD_ESTIMATES.replace("| 2026-11-26 |", "| 2026-11-25 |", 1)
    problems = estimates_problems(changed, SAMPLE_ARCHIVED)
    assert problems == ["2026-11-26-a-change: Archived must equal the date in the change name"]


def test_missing_rows_are_found() -> None:
    lines = GOOD_ESTIMATES.splitlines()
    missing = "\n".join(lines[:-1]) + "\n"
    assert estimates_problems(missing, SAMPLE_ARCHIVED) == ["2026-11-27-b-change: has no row"]


def archived_with_acceptance() -> list[str]:
    return sorted(p.name for p in ARCHIVE.iterdir() if (p / "acceptance.md").is_file())


def test_the_real_estimates_record_is_valid_and_has_a_row_for_every_acceptance_report() -> None:
    archived = archived_with_acceptance()
    assert archived, "no archived change has an acceptance report"
    text = (TEAM / "estimates.md").read_text(encoding="utf-8")
    assert estimates_problems(text, archived) == []


# --- the work-record skill ------------------------------------------------------

SKILL_ROW = re.compile(r"^\| (?P<role>.+?) \| (?P<skills>.+) \|$")


def listed_skills(text: str) -> list[str]:
    """Return the names in a frontmatter ``skills: [a, b]`` line; empty when absent."""
    value = frontmatter(text).get("skills", "")
    return [name.strip() for name in value.strip("[]").split(",") if name.strip()]


def roster_skill_rows(text: str) -> dict[str, list[str]]:
    """Return the Skills table of the roster: agent name to its skills.

    Only rows under the ``## Skills`` heading whose role is a backticked agent name count.
    """
    section = text.split("## Skills", 1)[-1].split("\n## ", 1)[0] if "## Skills" in text else ""
    rows: dict[str, list[str]] = {}
    for line in section.splitlines():
        match = SKILL_ROW.match(line)
        if match and re.fullmatch(r"`[a-z-]+`", match["role"]):
            rows[match["role"].strip("`")] = re.findall(r"`([a-z-]+)`", match["skills"])
    return rows


def missing_skill(skill: str, lists: dict[str, list[str]]) -> list[str]:
    """Return the names whose list lacks ``skill``."""
    return sorted(name for name, skills in lists.items() if skill not in skills)


def test_the_skills_of_a_frontmatter_line_are_listed() -> None:
    text = GOOD_AGENT.replace("effort: high\n", "effort: high\nskills: [a, work-record]\n")
    assert listed_skills(text) == ["a", "work-record"]
    assert listed_skills(GOOD_AGENT) == []


def test_only_agent_rows_of_the_skills_table_are_read() -> None:
    text = (
        "## Roles\n| `x` | `work-record` |\n\n## Skills\n\n| Role | Skills |\n|---|---|\n"
        "| Lead | `a` |\n| `b` | `a`, `work-record` |\n| `c` | `a` |\n\n## RASI\n| `d` | `a` |\n"
    )
    rows = roster_skill_rows(text)
    assert rows == {"b": ["a", "work-record"], "c": ["a"]}
    assert missing_skill("work-record", rows) == ["c"]


def test_every_agent_lists_the_work_record_skill() -> None:
    lists = {name: listed_skills(text) for name, text in agent_files().items()}
    assert lists, "no agent files"
    assert missing_skill("work-record", lists) == []


def test_every_agent_row_of_the_roster_lists_the_work_record_skill() -> None:
    rows = roster_skill_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    assert set(rows) == set(agent_files()), "the Skills table must have a row per agent"
    assert missing_skill("work-record", rows) == []


def test_commands_that_start_agents_name_the_lifecycle() -> None:
    files = {f: t for f, t in entry_points().items() if f != "SKILL.md" and mentioned_agents(t)}
    assert sorted(f for f, t in files.items() if "change-lifecycle" not in t) == []


# --- the diff-first-reading skill -------------------------------------------------

DIFF_FIRST_AGENTS = (
    "code-reviewer",
    "spec-reviewer",
    "ux-reviewer",
    "solution-architect",
    "prompt-auditor",
)


def test_the_reviewers_list_the_diff_first_skill() -> None:
    files = agent_files()
    lists = {name: listed_skills(files[name]) for name in DIFF_FIRST_AGENTS}
    assert missing_skill("diff-first-reading", lists) == []
    assert (ROOT / ".claude" / "skills" / "diff-first-reading" / "SKILL.md").is_file()


def test_the_rosters_skills_table_lists_the_diff_first_skill_for_the_reviewers() -> None:
    rows = roster_skill_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    lists = {name: rows.get(name, []) for name in DIFF_FIRST_AGENTS}
    assert missing_skill("diff-first-reading", lists) == []


def test_only_the_reviewers_list_the_diff_first_skill() -> None:
    others = {n: listed_skills(t) for n, t in agent_files().items() if n not in DIFF_FIRST_AGENTS}
    assert [n for n, skills in others.items() if "diff-first-reading" in skills] == []


# --- the skill-authoring skill ------------------------------------------------------

AUTHORING = ROOT / ".claude" / "skills" / "skill-authoring"
SOURCE_URLS = (
    "https://github.com/anthropics/skills/tree/main/skills/skill-creator",
    "https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev",
)


def test_the_prompt_auditor_lists_the_skill_authoring_skill() -> None:
    assert "skill-authoring" in listed_skills(agent_files()["prompt-auditor"])
    rows = roster_skill_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    assert "skill-authoring" in rows["prompt-auditor"]


def test_the_drafter_reads_the_skill_authoring_skill_by_path() -> None:
    text = agent_files()["drafter"]
    body = text.split("\n---\n", 1)[-1]
    assert "skill-authoring" in skills_read_by_path(body)
    assert "skill-authoring" not in listed_skills(text)
    rows = roster_skill_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    assert "skill-authoring" in rows["drafter"]


def test_starting_a_change_names_the_skill_authoring_skill() -> None:
    section = lifecycle_text().split("## Starting a change", 1)[1]
    assert "skill-authoring" in section.split("\n## ", 1)[0]


def test_starting_a_change_names_the_team_adoption_skill() -> None:
    section = lifecycle_text().split("## Starting a change", 1)[1]
    assert "team-adoption" in section.split("\n## ", 1)[0]


def test_the_lifecycle_names_the_subject_matter_expert_in_propose_verify_and_groom() -> None:
    text = lifecycle_text()
    sections = {s.split("\n", 1)[0]: s for s in text.split("\n## ")[1:]}
    starts = (
        ("1. INTAKE and PROPOSE", "`subject-matter-expert` in mode `consult`"),
        ("1. INTAKE and PROPOSE", "`subject-matter-expert` in mode `spec`"),
        ("3. VERIFY", "`subject-matter-expert` in mode `demo`"),
        ("7. GROOM", "`subject-matter-expert` in mode `consult`"),
    )
    for start, phrase in starts:
        section = next((b for h, b in sections.items() if h.startswith(start)), "")
        assert section, f"no section {start}"
        assert phrase in " ".join(section.split()), f"{start}: {phrase}"


def test_the_consult_command_starts_the_subject_matter_expert() -> None:
    text = (COMMANDS / "consult.md").read_text(encoding="utf-8")
    assert "[adhoc] subject-matter-expert" in text
    assert "[<change-name>] subject-matter-expert" in text


def test_the_skill_authoring_folder_holds_the_license_and_the_notice() -> None:
    license_text = (AUTHORING / "LICENSE.txt").read_text(encoding="utf-8").lstrip()
    assert license_text.startswith("Apache License")
    assert "Version 2.0" in license_text.splitlines()[1]
    assert "Copyright 2026 Anthropic, PBC." in license_text
    assert "END OF TERMS AND CONDITIONS" in license_text
    notice = (AUTHORING / "NOTICE.md").read_text(encoding="utf-8")
    assert [url for url in SOURCE_URLS if url not in notice] == []


# --- the reviewers guardrail (G1 answer 1) ------------------------------------------

STRONG = ("opus", "fable")


def reviewer_tier_problems(
    rows: dict[str, dict[str, str]], agents: dict[str, dict[str, str]]
) -> list[str]:
    """Every checker except the QA engineer defaults to opus or above, in the roster and files."""
    problems = []
    for name, row in sorted(rows.items()):
        if row["kind"] != "checker" or name == "qa-engineer":
            continue
        if row["model"] not in STRONG:
            problems.append(
                f"{name}: a checker other than qa-engineer must default to opus or above"
            )
        if name in agents and agents[name].get("model") not in STRONG:
            problems.append(f"{name}: the agent file's model must be opus or above")
    return problems


def test_a_sonnet_checker_in_the_roster_breaks_the_reviewers_guardrail() -> None:
    rows = roster("a checker sonnet high", "b checker opus high", "c maker sonnet medium")
    agents = {n: {"model": r["model"]} for n, r in rows.items()}
    problems = reviewer_tier_problems(rows, agents)
    assert problems == [
        "a: a checker other than qa-engineer must default to opus or above",
        "a: the agent file's model must be opus or above",
    ]


def test_a_sonnet_agent_file_breaks_the_reviewers_guardrail_though_the_roster_says_opus() -> None:
    rows = roster("a checker opus high")
    assert reviewer_tier_problems(rows, {"a": {"model": "sonnet"}}) == [
        "a: the agent file's model must be opus or above"
    ]


def test_the_qa_engineer_and_the_makers_are_exempt_from_the_reviewers_guardrail() -> None:
    rows = roster("qa-engineer checker sonnet medium", "m maker sonnet medium", "f checker fable x")
    agents = {n: {"model": r["model"]} for n, r in rows.items()}
    assert reviewer_tier_problems(rows, agents) == []


def test_every_checker_but_the_qa_engineer_defaults_to_opus_or_above() -> None:
    rows = roster_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    agents = {name: frontmatter(text) for name, text in agent_files().items()}
    assert rows, "roster.md has no tier table"
    assert reviewer_tier_problems(rows, agents) == []


def test_the_roster_states_the_reviewers_guardrail() -> None:
    text = (TEAM / "roster.md").read_text(encoding="utf-8")
    guardrails = text.split("## Guardrails", 1)[1].split("\n## ", 1)[0]
    assert "opus or above" in guardrails
    assert "qa-engineer" in guardrails


# --- the lessons record (ADR-20) ------------------------------------------------------

GOOD_LESSONS = """# Team lessons

Free text. Not an entry.

## L-01 First lesson
- kind: lesson
- status: applied
- since: 2026-11-27, R-02
- evidence: something
- applied in:
  - core: `.claude/skills/x/SKILL.md` (Section)
  - adapter: `adapter.md` (Scripts); on a new project: copy it and measure

## L-03 Third one, with a gap before it
- kind: practice
- status: trial until R-03
- since: 2026-11-27, R-02
- evidence: more
- outside skills: enforced: `check.py` refuses a violation

- applied in:
  - core: `core.md`

## L-05 An authority
- kind: user-correction
- status: applied
- since: 2026-11-27, R-02
- evidence: the user decided
- outside skills: authority: the user's tier decision
- applied in:
  - core: `docs/team/roster.md` (Tiers)

## L-07 Always on
- kind: lesson
- status: applied
- since: 2026-11-27, R-02
- evidence: a real loss
- outside skills: always-on: must hold before any skill loads
- applied in:
  - adapter: `instructions.md` (Safety); on a new project: write it again
"""
INSTRUCTIONS = "instructions.md"
ENFORCED = "- outside skills: enforced: `check.py` refuses a violation"


@pytest.fixture
def lessons_root(tmp_path: Path) -> Path:
    for name in (
        "core.md",
        "adapter.md",
        ".claude/skills/x/SKILL.md",
        "docs/team/roster.md",
        "check.py",
        "instructions.md",
    ):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")
    return tmp_path


def test_a_good_lessons_record_has_no_problems(lessons_root: Path) -> None:
    assert lessons_problems(GOOD_LESSONS, 2, lessons_root, instructions=INSTRUCTIONS) == []


CORE_ITEM = "  - core: `.claude/skills/x/SKILL.md` (Section)"
NEW_PROJECT = "; on a new project: copy it and measure"
SINCE = "- since: 2026-11-27, R-02\n- evidence: more"


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        (("## L-03 Third", "## L-01 Third"), "L-01: number is not unique"),
        (("## L-03 Third", "## L-00 Third"), "L-00: numbers must increase"),
        (("## L-03 Third", "## L-3 Third"), "bad entry heading: ## L-3 Third"),
        (("- kind: lesson\n- status: applied", "- status: applied\n- kind: lesson"), "L-01: f"),
        (("- evidence: something\n", ""), "L-01: fields"),
        (("- kind: lesson", "- kind: hunch"), "L-01: kind must be one of"),
        (("- status: applied", "- status: done"), "L-01: status must be"),
        (("- status: applied", "- status: retired at R-02"), "L-01: status must be"),
        (("- status: trial until R-03", "- status: trial until R-02"), "L-03: trial is overdue"),
        ((SINCE, SINCE.replace("2026-11-27, R-02", "yesterday")), "L-03: since must be"),
        (("- applied in:\n" + CORE_ITEM, "- applied in: here\n" + CORE_ITEM), "has nothing"),
        (("- applied in:\n  - core: `core.md`\n", "- applied in:\n"), "L-03: applied in needs"),
        ((CORE_ITEM, CORE_ITEM.replace("x/SKILL", "y/SKILL")), "applied-in path does not exist"),
        ((CORE_ITEM, "  - both: `core.md`"), "L-01: bad applied-in sub-item"),
        ((NEW_PROJECT, " (no way to repeat it)"), "L-01: an adapter line needs"),
        ((NEW_PROJECT, "; on a new project: "), "L-01: an adapter line needs"),
        (
            ("- evidence: something\n", "- evidence: something\n- extra: z\n"),
            "L-01: fields must be kind, status, since, evidence, optionally outside skills, "
            "then applied in, in this order",
        ),
        (
            (ENFORCED, "- outside skills: whatever"),
            "L-03: outside skills must be authority, enforced or always-on, then ': <why>'",
        ),
        (
            (ENFORCED, "- outside skills: enforced:"),
            "L-03: outside skills must be authority, enforced or always-on, then ': <why>'",
        ),
        (
            (ENFORCED + "\n", ""),
            "L-03: an applied lesson needs a core skill in applied in, or outside skills",
        ),
        (
            (
                "- evidence: something\n",
                "- evidence: something\n- outside skills: enforced: `check.py`\n",
            ),
            "L-01: outside skills is given, but a core skill applies the lesson",
        ),
        (
            ("`docs/team/roster.md`", "`core.md`"),
            "L-05: an authority lesson needs a core sub-item naming the roster",
        ),
        (
            ("`check.py` refuses", "`core.md` refuses"),
            "L-03: an enforced lesson's why must name an existing checking file in backticks, "
            "not a Markdown file",
        ),
        (
            ("`check.py` refuses", "`gone.py` refuses"),
            "L-03: an enforced lesson's why must name an existing checking file in backticks, "
            "not a Markdown file",
        ),
        (
            (CORE_ITEM + "\n", ""),
            "L-01: an applied lesson needs a core skill in applied in, or outside skills",
        ),
        (
            (
                "- outside skills: authority: the user's tier decision\n- applied in:\n"
                "  - core: `docs/team/roster.md` (Tiers)",
                "- applied in:\n  - core: `docs/team/roster.md` (Tiers)\n"
                "- outside skills: authority: the user's tier decision",
            ),
            "L-05: " + FIELDS_MESSAGE,
        ),
        (
            (
                "- outside skills: authority: the user's tier decision",
                "- outside skills: authority: ",
            ),
            "L-05: outside skills must be authority, enforced or always-on, then ': <why>'",
        ),
        (
            ("`check.py` refuses", "`.claude` refuses"),
            "L-03: an enforced lesson's why must name an existing checking file in backticks, "
            "not a Markdown file",
        ),
        (
            ("`instructions.md` (Safety)", "`adapter.md` (Safety)"),
            "L-07: an always-on lesson needs an adapter sub-item naming the project instructions",
        ),
    ],
)  # fmt: skip
def test_each_lessons_rule_has_a_sample_that_breaks_it(
    lessons_root: Path, change: tuple[str, str], expected: str
) -> None:
    assert change[0] in GOOD_LESSONS
    text = GOOD_LESSONS.replace(*change)
    problems = lessons_problems(text, 2, lessons_root, instructions=INSTRUCTIONS)
    assert any(expected in p for p in problems), problems


def test_an_enforced_why_naming_an_absolute_path_is_refused(lessons_root: Path) -> None:
    absolute = f"`{lessons_root / 'check.py'}` refuses"
    assert "`check.py` refuses" in GOOD_LESSONS
    text = GOOD_LESSONS.replace("`check.py` refuses", absolute)
    problems = lessons_problems(text, 2, lessons_root, instructions=INSTRUCTIONS)
    expected = (
        "L-03: an enforced lesson's why must name an existing checking file in backticks, "
        "not a Markdown file"
    )
    assert any(expected in p for p in problems), problems


def test_a_trial_in_a_later_retro_and_a_retired_entry_are_accepted(lessons_root: Path) -> None:
    text = GOOD_LESSONS.replace("trial until R-03", "retired at R-02: it did not pay")
    assert lessons_problems(text, 2, lessons_root, instructions=INSTRUCTIONS) == []
    assert lessons_problems(GOOD_LESSONS, 1, lessons_root, instructions=INSTRUCTIONS) == []


def test_a_retired_entry_needs_neither_a_core_skill_nor_outside_skills(lessons_root: Path) -> None:
    text = GOOD_LESSONS.replace("trial until R-03", "retired at R-02: it did not pay")
    text = text.replace(ENFORCED + "\n", "")
    assert lessons_problems(text, 2, lessons_root, instructions=INSTRUCTIONS) == []


def test_the_last_retro_number_is_the_highest_heading() -> None:
    log = "# Team retro log\n\n## R-01 2026-11-26 | changes: a | rows: 1\n## R-12 x\n## R-03 y\n"
    assert last_retro_number(log) == 12
    assert last_retro_number("# Team retro log\n") == 0


# --- the devops engineer (add-devops-engineer, D5 and D7) ---------------------------


def roster_section(name: str) -> list[str]:
    """The lines of one ``##`` section of the roster."""
    text = (TEAM / "roster.md").read_text(encoding="utf-8")
    return text.split(f"## {name}", 1)[1].split("\n## ", 1)[0].splitlines()


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def test_the_roster_roles_table_has_the_devops_engineer() -> None:
    rows = [table_cells(line) for line in roster_section("Roles") if line.startswith("|")]
    found = [row for row in rows if row[0] == "Devops engineer"]
    assert len(found) == 1, "the Roles table needs one `Devops engineer` row"
    assert "`devops-engineer`" in found[0][2]
    assert "maker" in found[0][2]


def test_the_roster_skills_row_of_the_devops_engineer_equals_the_agent_file() -> None:
    rows = roster_skill_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    assert "devops-engineer" in rows, "the Skills table needs a `devops-engineer` row"
    assert rows["devops-engineer"] == listed_skills(agent_files()["devops-engineer"])
    assert rows["devops-engineer"] == [
        "tdd-red-green",
        "review-checklist",
        "findings-format",
        "build-and-environment",
        "work-record",
    ]


def test_the_rasi_table_has_a_devops_column_and_the_scripts_row() -> None:
    lines = [line for line in roster_section("RASI") if line.startswith("|")]
    header = table_cells(lines[0])
    assert "DevOps" in header, "the RASI table needs a `DevOps` column"
    column = header.index("DevOps")
    rows = {table_cells(line)[0]: table_cells(line) for line in lines[2:]}
    assert rows["Scripts, build and environment to green"][column] == "R"
    assert rows["Code to green"][column] == "\N{EN DASH}"
    assert {len(row) for row in rows.values()} == {len(header)}


# --- the drafter (ADR-34, design D4) --------------------------------------------------

DRAFTER_R_ROWS = {"Proposal and spec delta", "Backlog hygiene"}
DRAFTER_S_ROWS = {
    "Backlog grooming and the work plan's order",
    "Accept the result (G2)",
    "Commit and archive",
    "Retro and tier changes",
    "Performance review of the agents and the Lead",
}


def test_the_roles_table_has_a_drafter_row_naming_the_agent() -> None:
    rows = {table_cells(line)[0]: table_cells(line) for line in roster_section("Roles")}
    assert "Drafter" in rows
    assert "`drafter`" in rows["Drafter"][-1]


def test_the_drafters_skills_row_equals_its_agent_file() -> None:
    rows = roster_skill_rows((TEAM / "roster.md").read_text(encoding="utf-8"))
    # the skill it reads by path (skill-authoring) is a note in the row, not in the frontmatter
    listed_in_row = [name for name in rows["drafter"] if name != "skill-authoring"]
    assert listed_in_row == listed_skills(agent_files()["drafter"])


def test_the_rasi_table_has_a_drafter_column_with_r_s_and_dashes() -> None:
    lines = [line for line in roster_section("RASI") if line.startswith("|")]
    header = table_cells(lines[0])
    assert "Drafter" in header, "the RASI table needs a `Drafter` column"
    column = header.index("Drafter")
    rows = {table_cells(line)[0]: table_cells(line) for line in lines[2:]}
    assert {len(row) for row in rows.values()} == {len(header)}
    letters = {activity: row[column] for activity, row in rows.items()}
    assert {a for a, letter in letters.items() if letter == "R"} == DRAFTER_R_ROWS
    assert {a for a, letter in letters.items() if letter == "S"} == DRAFTER_S_ROWS
    others = set(letters) - DRAFTER_R_ROWS - DRAFTER_S_ROWS
    assert others, "the other rows exist"
    assert {letters[a] for a in others} == {"\N{EN DASH}"}


def test_the_lifecycle_and_retro_skills_name_the_drafter() -> None:
    retro = ROOT / ".claude" / "skills" / "team-retro" / "SKILL.md"
    assert "`drafter`" in lifecycle_text()
    assert "`drafter`" in retro.read_text(encoding="utf-8")


# --- split-change-lifecycle (D4): the core and its phase files ------------------------

PHASE_FILES = ("agents", "propose", "build", "verify", "accept", "close", "groom")
LIFECYCLE_DIR = ROOT / ".claude" / "skills" / "change-lifecycle"
HEADINGS_ONCE = (
    "## Rituals",
    "## Starting a change",
    "## Starting agents",
    "## 1. INTAKE and PROPOSE",
    "## G1: <change-name>",
    "## 2. BUILD",
    "## 3. VERIFY",
    "### Findings format",
    "### Findings policy",
    "## 4. G2: the acceptance report",
    "## 5. CLOSE",
    "## 6. LEARN: the retro",
    "## 7. GROOM: the backlog grooming",
    "## Grooming: <date>",
)


def core_text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_the_core_has_at_most_20000_characters() -> None:
    # Red today: SKILL.md is 48,870 bytes, over what a compaction keeps.
    assert len(core_text()) <= 20_000


def test_the_phase_files_table_names_every_other_md_file_and_each_exists() -> None:
    # Red today: the core has no `## Phase files` table, so it names no file.
    named = phase_file_names(core_text())
    others = sorted(p.name for p in LIFECYCLE_DIR.glob("*.md") if p.name != "SKILL.md")
    assert named, "the core has no Phase files table"
    assert sorted(named) == others
    assert [n for n in named if not (LIFECYCLE_DIR / n).is_file()] == []


def test_the_folder_holds_the_seven_phase_files_the_design_names() -> None:
    # Red today: no phase file exists; this makes (c) fail for the right reason, not pass empty.
    present = sorted(p.stem for p in LIFECYCLE_DIR.glob("*.md") if p.name != "SKILL.md")
    assert present == sorted(PHASE_FILES)


def test_a_phase_file_over_100_lines_starts_with_a_table_of_contents() -> None:
    files = [LIFECYCLE_DIR / f"{n}.md" for n in PHASE_FILES]
    assert [f.name for f in files if not f.is_file()] == [], "phase files are missing"
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        if len(lines) > 100:
            head = "\n".join(lines[:15]).lower()
            assert "contents" in head, path.name


def test_the_phase_files_section_holds_the_reading_rule() -> None:
    section = " ".join(phase_files_section(core_text()).split())
    assert "Read a phase's file in full before its first step" in section
    assert "After a compaction" in section


def test_the_whole_lifecycle_holds_each_heading_once() -> None:
    # Boundary guard: passes on the single file and must keep passing after the split.
    lines = lifecycle_text().splitlines()
    for heading in HEADINGS_ONCE:
        found = [ln for ln in lines if ln == heading or ln.startswith(f"{heading} (")]
        assert len(found) == 1, heading
