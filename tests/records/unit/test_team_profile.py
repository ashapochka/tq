"""Checks that the agent team is a reusable core plus a project adapter (ADR-17).

The core (agents and skills) must name no project fact; those live in the project
profile, ``docs/team/profile.md``, whose paths and scripts must exist. Skills carry
procedure, never tools, and every reviewer reports in the shared findings format.
Like the other doc tests, each checker is tested on a sample that breaks it first.
"""

import re
from pathlib import Path

from support.team_files import AGENTS, ROOT, frontmatter, frontmatter_block

PROFILE = ROOT / "docs" / "team" / "profile.md"
SKILLS = ROOT / ".claude" / "skills"
PROFILE_SECTIONS = ("Product", "Running safely", "Gates", "Paths", "Scripts", "Test layers")
REVIEWERS = (
    "code-reviewer",
    "spec-reviewer",
    "solution-architect",
    "qa-engineer",
    "prompt-auditor",
)
FINDINGS_WORDS = (
    "blocker", "major", "minor", "auto-fix", "backlog", "escalate", "crash", "wrong", "rough",
)  # fmt: skip
BACKTICKED = re.compile(r"`([^`]+)`")
SCRIPT = re.compile(r"\bscripts/[\w/]+\.py\b")


def sections(text: str) -> dict[str, list[str]]:
    """Return each ``## `` section's bullet lines."""
    found: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            found[current] = []
        elif current is not None and line.startswith("- "):
            found[current].append(line[2:])
    return found


def profile_problems(text: str, root: Path) -> list[str]:
    """Missing sections, and paths or scripts named by the profile that do not exist."""
    parts = sections(text)
    problems = [f"missing section '{name}'" for name in PROFILE_SECTIONS if name not in parts]
    for line in parts.get("Paths", []):
        for value in BACKTICKED.findall(line):
            if not (root / value).exists():
                problems.append(f"path does not exist: {value}")
    for line in parts.get("Scripts", []):
        scripts = SCRIPT.findall(line)
        if not scripts:
            problems.append(f"a Scripts entry names no script file: {line}")
        for script in scripts:
            if not (root / script).is_file():
                problems.append(f"script does not exist: {script}")
    return problems


def project_terms(text: str) -> set[str]:
    """The words no core file may use: product name, command, and product script names."""
    parts = sections(text)
    terms: set[str] = set()
    for line in parts.get("Product", []):
        key, _, value = line.partition(":")
        if key.strip() in ("name", "command"):
            terms.update(BACKTICKED.findall(value))
    for line in parts.get("Scripts", []):
        terms.update(Path(script).name for script in SCRIPT.findall(line))
    return terms


def core_text(text: str) -> str:
    """A core file's text without its ``hooks:`` frontmatter, the one adapter exception."""
    block = frontmatter_block(text)
    kept, skipping = [], False
    for line in block.splitlines():
        if line.startswith("hooks:"):
            skipping = True
        elif not line.startswith(" "):
            skipping = False
        if not skipping:
            kept.append(line)
    body = text.split("---", 2)[2] if block else text
    return "\n".join(kept) + "\n" + body


# A term counts only as a whole word: "tq" in "src/tq/" counts, in "TqError" or "tqx" not.
WHOLE_WORD = r"(?<!\w){}(?!\w)"


def term_problems(name: str, text: str, terms: set[str]) -> list[str]:
    body = core_text(text)
    return [
        f"{name} names the project term {term!r}"
        for term in sorted(terms)
        if re.search(WHOLE_WORD.format(re.escape(term)), body)
    ]


def skills_of(text: str) -> list[str]:
    value = frontmatter(text).get("skills", "").strip().strip("[]")
    return [s.strip() for s in value.split(",") if s.strip()]


SKILL_PATH = re.compile(r"\.claude/skills/([a-z0-9-]+)/SKILL\.md")
ARCHITECT_PATH_SKILLS = (
    "architecture-evaluation",
    "architecture-views",
    "architecture-design",
    "risk-assessment",
)


def skills_read_by_path(text: str) -> list[str]:
    """The names ``<n>`` of every ``.claude/skills/<n>/SKILL.md`` in a body, first seen first."""
    names: list[str] = []
    for name in SKILL_PATH.findall(text):
        if name not in names:
            names.append(name)
    return names


def skills_used(text: str) -> list[str]:
    """Every skill an agent uses: the frontmatter list, then the ones it reads by path."""
    listed = skills_of(text)
    return listed + [s for s in skills_read_by_path(text) if s not in listed]


def unknown_skills(texts: dict[str, str], skills: set[str]) -> list[str]:
    """The skills the agents use (listed or read by path) that are not in ``skills``."""
    used = {s for text in texts.values() for s in skills_used(text)}
    return sorted(used - skills)


def path_skill_tool_problems(texts: dict[str, str], skills: dict[str, str]) -> list[str]:
    """A skill that an agent reads by path must have no ``allowed-tools`` (decision rule 5)."""
    named = sorted({s for text in texts.values() for s in skills_read_by_path(text)})
    return [p for name in named if name in skills for p in skill_tool_problems(name, skills[name])]


def paths_entries(text: str) -> dict[str, str]:
    """The profile's Paths lines as key to first backticked path."""
    entries: dict[str, str] = {}
    for line in sections(text).get("Paths", []):
        key, _, value = line.partition(": ")
        found = BACKTICKED.findall(value)
        if found:
            entries[key] = found[0]
    return entries


def skills_form_problems(name: str, text: str) -> list[str]:
    """A ``skills:`` value must be the flow form ``[a, b]``, which ``skills_of`` reads."""
    keys = frontmatter(text)
    if "skills" in keys and not keys["skills"].startswith("["):
        return [f"{name}: write skills in the flow form [a, b]"]
    return []


def skill_tool_problems(name: str, text: str) -> list[str]:
    """A skill carries procedure, never tools (ADR-17)."""
    if re.search(r"^allowed-tools\s*:", frontmatter_block(text), re.MULTILINE):
        return [f"{name}: skills carry procedure, not tools"]
    return []


# --- the checkers can fail ---------------------------------------------------

SAMPLE_PROFILE = """# Profile
## Product
- name: `zz`
- command: `zz`
## Running safely
- never on real data
## Gates
- `make test`
## Paths
- specs: `nowhere/specs/`
## Scripts
- QA runner: `uv run python scripts/zz_run.py`
## Test layers
- unit
"""


def test_profile_problems_are_found(tmp_path: Path) -> None:
    problems = profile_problems(SAMPLE_PROFILE.replace("## Gates", "## Gate"), tmp_path)
    assert "missing section 'Gates'" in problems
    assert "path does not exist: nowhere/specs/" in problems
    assert "script does not exist: scripts/zz_run.py" in problems
    bare = SAMPLE_PROFILE.replace("scripts/zz_run.py", "zz-run")
    assert (
        "a Scripts entry names no script file: QA runner: `uv run python zz-run`"
        in profile_problems(bare, tmp_path)
    )


def test_project_terms_come_from_the_profile() -> None:
    assert project_terms(SAMPLE_PROFILE) == {"zz", "zz_run.py"}
    assert project_terms("# Profile\n## Product\n- description: a thing\n") == set()


def test_a_project_term_in_a_core_file_is_found() -> None:
    terms = {"zz", "zz_run.py"}
    assert term_problems("a", "Run `zz` with scripts/zz_run.py.", terms) == [
        "a names the project term 'zz'",
        "a names the project term 'zz_run.py'",
    ]
    assert term_problems("b", "ZzError and zzz and pizza are fine.", terms) == []
    hooked = "---\nname: q\nhooks:\n  Pre:\n    - zz_run.py\ndescription: runs zz\n---\nBody"
    assert term_problems("c", hooked, terms) == ["c names the project term 'zz'"]
    assert term_problems("e", hooked.replace("runs zz", "runs"), terms) == []
    body_hooks = "---\nname: q\n---\nhooks:\n  - zz_run.py"
    assert term_problems("d", body_hooks, terms) == ["d names the project term 'zz_run.py'"]


def test_skills_are_read_from_frontmatter() -> None:
    assert skills_of("---\nname: a\nskills: [x-one, y-two]\n---\n") == ["x-one", "y-two"]
    assert skills_of("---\nname: a\n---\n") == []
    assert skills_form_problems("a", "---\nname: a\nskills:\n  - x-one\n---\n") == [
        "a: write skills in the flow form [a, b]"
    ]


def test_a_skill_with_tools_is_found() -> None:
    sample = "---\nname: s\ndescription: d\nallowed-tools: Bash\n---\nBody"
    assert skill_tool_problems("s", sample) == ["s: skills carry procedure, not tools"]
    assert skill_tool_problems("s", sample.replace("allowed-tools: Bash\n", "")) == []


ARCHITECT_BODY = (
    "---\nname: a\nskills: [x-one]\n---\nRead `.claude/skills/m-one/SKILL.md` and\n"
    ".claude/skills/m-two/SKILL.md, then .claude/skills/m-one/SKILL.md again.\n"
)


def test_skills_read_by_path_are_listed_in_order_of_first_appearance() -> None:
    assert skills_read_by_path(ARCHITECT_BODY) == ["m-one", "m-two"]
    assert skills_read_by_path("no paths, .claude/skills/x/NOTES.md, skills/y/SKILL.md") == []
    assert skills_used(ARCHITECT_BODY) == ["x-one", "m-one", "m-two"]


def test_a_path_to_a_missing_skill_is_found() -> None:
    texts = {"a": ARCHITECT_BODY}
    assert unknown_skills(texts, {"x-one", "m-one"}) == ["m-two"]
    assert unknown_skills(texts, {"x-one", "m-one", "m-two"}) == []


def test_a_skill_read_by_path_with_tools_is_found() -> None:
    agents = {"a": ARCHITECT_BODY}
    skills = {
        "m-one": "---\nname: m-one\ndescription: d\nallowed-tools: Bash\n---\nBody",
        "m-two": "---\nname: m-two\ndescription: d\n---\nBody",
        "other": "---\nname: other\ndescription: d\nallowed-tools: Bash\n---\nBody",
    }
    assert path_skill_tool_problems(agents, skills) == ["m-one: skills carry procedure, not tools"]
    assert path_skill_tool_problems(agents, {"m-two": skills["m-two"]}) == []


def test_the_paths_keys_are_read() -> None:
    assert paths_entries(SAMPLE_PROFILE) == {"specs": "nowhere/specs/"}
    assert paths_entries(SAMPLE_PROFILE.replace("- specs: `nowhere/specs/`", "- plain: none")) == {}


# --- the repository ------------------------------------------------------------


def profile_text() -> str:
    return PROFILE.read_text(encoding="utf-8")


def skill_files() -> dict[str, str]:
    return {p.parent.name: p.read_text(encoding="utf-8") for p in sorted(SKILLS.glob("*/SKILL.md"))}


def core_files() -> dict[str, str]:
    agents = {f"agent {p.stem}": p.read_text(encoding="utf-8") for p in sorted(AGENTS.glob("*.md"))}
    skills = {f"skill {name}": text for name, text in skill_files().items()}
    record = {"record lessons": (ROOT / "docs" / "team" / "lessons.md").read_text(encoding="utf-8")}
    return agents | skills | record


WATCHED_KEY = "watched at G2 (maker edits listed, B-37)"


def watched_paths(text: str) -> list[str]:
    """The backticked paths of the Paths line that starts with the watched-at-G2 key."""
    for line in sections(text).get("Paths", []):
        if line.startswith(f"{WATCHED_KEY}: "):
            return BACKTICKED.findall(line.partition(": ")[2])
    return []


def test_the_profile_is_complete_and_true() -> None:
    assert profile_problems(profile_text(), ROOT) == []


def test_the_watched_paths_key_is_read_like_the_other_paths_lines(tmp_path: Path) -> None:
    sample = SAMPLE_PROFILE.replace(
        "- specs: `nowhere/specs/`",
        f"- {WATCHED_KEY}: `a.py`, `b/`\n- specs: `c.py`",
    )
    assert watched_paths(sample) == ["a.py", "b/"]
    assert watched_paths(SAMPLE_PROFILE) == []
    problems = profile_problems(sample, tmp_path)
    assert "path does not exist: a.py" in problems
    assert "path does not exist: b/" in problems


def test_the_profile_lists_the_paths_watched_at_g2() -> None:
    paths = watched_paths(profile_text())
    assert {
        "tests/shared/unit/test_architecture.py",
        "tests/tooling/unit/test_maker_lanes.py",
        "tests/records/unit/test_team_docs.py",
        "tests/records/unit/test_team_profile.py",
        "tests/tooling/unit/test_review_diff.py",
        "scripts/review_diff.py",
        "scripts/agent_costs.py",
        "scripts/team_lib/",
    } <= set(paths)
    assert [p for p in paths if not (ROOT / p).exists()] == []


def test_the_lessons_record_is_one_of_the_core_files_of_the_term_check() -> None:
    assert "record lessons" in core_files()


def test_the_profile_declares_project_terms() -> None:
    assert {"tq"} <= project_terms(profile_text())


def test_the_core_names_no_project_term() -> None:
    terms = project_terms(profile_text())
    problems = [p for name, text in core_files().items() for p in term_problems(name, text, terms)]
    assert problems == []


def test_every_skill_has_a_name_and_description_and_no_tools() -> None:
    for name, text in skill_files().items():
        keys = frontmatter(text)
        assert keys.get("name") == name, name
        assert keys.get("description"), name
        assert skill_tool_problems(name, text) == []


def test_agents_name_only_existing_skills_and_every_skill_is_used() -> None:
    skills = set(skill_files())
    texts = {p.stem: p.read_text(encoding="utf-8") for p in AGENTS.glob("*.md")}
    assert [p for name, text in texts.items() for p in skills_form_problems(name, text)] == []
    used = {s for text in texts.values() for s in skills_used(text)}
    lifecycle = skill_files()["change-lifecycle"]
    named = {s for s in skills if f"`{s}`" in lifecycle}
    assert unknown_skills(texts, skills) == []
    assert sorted(skills - used - named - {"change-lifecycle"}) == []


def architect_text() -> str:
    return (AGENTS / "solution-architect.md").read_text(encoding="utf-8")


def test_the_architect_names_the_four_method_skills_by_path() -> None:
    assert set(ARCHITECT_PATH_SKILLS) <= set(skills_read_by_path(architect_text()))


def test_the_architect_lists_no_method_skill_in_its_frontmatter() -> None:
    assert [s for s in skills_of(architect_text()) if s in ARCHITECT_PATH_SKILLS] == []


def test_no_agent_lists_an_architecture_method_skill_in_its_frontmatter() -> None:
    texts = {p.stem: p.read_text(encoding="utf-8") for p in AGENTS.glob("*.md")}
    listed = {n: [s for s in skills_of(t) if s in ARCHITECT_PATH_SKILLS] for n, t in texts.items()}
    assert {n: s for n, s in listed.items() if s} == {}


def test_no_skill_an_agent_reads_by_path_has_tools() -> None:
    texts = {p.stem: p.read_text(encoding="utf-8") for p in AGENTS.glob("*.md")}
    assert {s for t in texts.values() for s in skills_read_by_path(t)}, "no agent reads a skill"
    assert path_skill_tool_problems(texts, skill_files()) == []


def test_the_lifecycle_names_the_estimate_and_risk_skills_and_labels() -> None:
    lifecycle = skill_files()["change-lifecycle"]
    assert "`effort-estimation`" in lifecycle
    assert "`risk-assessment`" in lifecycle
    assert re.search(r"^Size: .*\bEstimate: ", lifecycle, re.MULTILINE)
    assert re.search(r"^Risks: ", lifecycle, re.MULTILINE)


def test_the_profile_paths_have_the_risk_register_and_the_estimates_record() -> None:
    entries = paths_entries(profile_text())
    assert entries.get("risk register") == "docs/architecture/risks.md"
    assert entries.get("estimates record") == "docs/team/estimates.md"


def test_every_reviewer_reports_in_the_findings_format() -> None:
    for agent in REVIEWERS:
        text = (AGENTS / f"{agent}.md").read_text(encoding="utf-8")
        assert "findings-format" in skills_of(text), agent
        report = text[text.lower().index("report\n") :]  # the report section's heading
        assert "`findings-format`" in report, agent


def test_the_findings_format_keeps_the_severities_classes_and_qa_mapping() -> None:
    text = skill_files()["findings-format"]
    assert [w for w in FINDINGS_WORDS if not re.search(rf"\b{w}\b", text)] == []
    for qa, severity in (("crash", "blocker"), ("wrong", "major"), ("rough", "minor")):
        assert re.search(rf"\*\*{qa} → {severity}\*\*", text), qa
