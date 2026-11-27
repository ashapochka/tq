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

import pytest

from support.team_files import AGENTS, ROOT, frontmatter

COMMANDS = ROOT / ".claude" / "commands"
SKILL = ROOT / ".claude" / "skills" / "change-lifecycle" / "SKILL.md"
TEAM = ROOT / "docs" / "team"

# Documented subagent frontmatter fields (code.claude.com/docs/en/sub-agents, 2026-11-26).
KNOWN_KEYS = {
    "name", "description", "tools", "disallowedTools", "model", "effort",
    "permissionMode", "maxTurns", "autoCompactWindow", "skills", "mcpServers",
    "hooks", "memory", "background", "omitClaudeMd", "isolation", "color",
    "initialPrompt", "experimental",
}  # fmt: skip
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
    lines = (TEAM / "agent-runs.csv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == LEDGER_HEADER


def test_retro_log_headings_have_the_format() -> None:
    lines = (TEAM / "retro-log.md").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "# Team retro log"
    bad = [line for line in lines if line.startswith("## ") and not RETRO_HEADING.match(line)]
    assert bad == []


def entry_points() -> dict[str, str]:
    files = {p.name: p.read_text(encoding="utf-8") for p in sorted(COMMANDS.glob("*.md"))}
    files["SKILL.md"] = SKILL.read_text(encoding="utf-8")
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
    names = (TEAM / ".retro").read_text(encoding="utf-8").split()
    archives = {p.name for p in ARCHIVE.iterdir()}
    assert names, ".retro is empty"
    assert sorted(set(names) - archives) == []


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
