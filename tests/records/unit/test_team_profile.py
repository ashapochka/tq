"""Checks that the agent team is a reusable core plus a project adapter (ADR-17).

The core (agents and skills) must name no project fact; those live in the project
profile, ``docs/team/profile.md``, whose seven sections exist and whose scripts must exist;
where things live is the map's (ADR-37). Skills carry
procedure, never tools, and every reviewer reports in the shared findings format.
The profile checker is in ``tests/support/profile_checks.py``; the real profile and the
map are checked in ``tests/shared/unit/test_structure_map_shared.py``. Each checker here is
tested on a sample that breaks it first.
"""

import re
from pathlib import Path

import pytest

from support.profile_checks import (
    PROFILE_SECTIONS,
    profile_problems,
    project_terms,
    term_problems,
)
from support.team_files import (
    AGENTS,
    ROOT,
    frontmatter,
    frontmatter_block,
    lifecycle_text,
    skill_body_lines,
    skill_folder_files,
    skill_standard_problems,
    skills_read_by_path,
)

SKILLS = ROOT / ".claude" / "skills"
REVIEWERS = (
    "code-reviewer",
    "spec-reviewer",
    "solution-architect",
    "qa-engineer",
    "prompt-auditor",
    "subject-matter-expert",
)
DOMAIN_SKILLS = ROOT / ".claude" / "domain-skills"
FINDINGS_WORDS = (
    "blocker", "major", "minor", "auto-fix", "backlog", "escalate", "crash", "wrong", "rough",
)  # fmt: skip


def skills_of(text: str) -> list[str]:
    value = frontmatter(text).get("skills", "").strip().strip("[]")
    return [s.strip() for s in value.split(",") if s.strip()]


ARCHITECT_PATH_SKILLS = (
    "architecture-evaluation",
    "architecture-views",
    "architecture-design",
    "risk-assessment",
)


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
## Scripts
- QA runner: `uv run python scripts/zz_run.py`
## Build and environment
- package manager: `uv`
## Notices
- channel: none
## Test layers
- unit
"""


def test_the_profile_sections_are_the_seven_of_the_decision() -> None:
    assert PROFILE_SECTIONS == (
        "Product",
        "Running safely",
        "Gates",
        "Scripts",
        "Build and environment",
        "Notices",
        "Test layers",
    )


def test_profile_problems_are_found(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "zz_run.py").write_text("x", encoding="utf-8")
    assert profile_problems(SAMPLE_PROFILE, tmp_path) == []
    problems = profile_problems(SAMPLE_PROFILE.replace("## Gates", "## Gate"), tmp_path)
    assert "missing section 'Gates'" in problems
    absent = profile_problems(SAMPLE_PROFILE, tmp_path / "other")
    assert "script does not exist: scripts/zz_run.py" in absent
    bare = SAMPLE_PROFILE.replace("scripts/zz_run.py", "zz-run")
    assert (
        "a Scripts entry names no script file: QA runner: `uv run python zz-run`"
        in profile_problems(bare, tmp_path)
    )


def test_each_of_the_seven_sections_is_required(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "zz_run.py").write_text("x", encoding="utf-8")
    for name in PROFILE_SECTIONS:
        sample = SAMPLE_PROFILE.replace(f"## {name}\n", f"## {name} gone\n")
        problems = profile_problems(sample, tmp_path)
        assert f"missing section '{name}'" in problems, name


def test_a_profile_with_a_paths_section_is_a_problem(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "zz_run.py").write_text("x", encoding="utf-8")
    sample = SAMPLE_PROFILE.replace("## Scripts", "## Paths\n- specs: `nowhere/`\n## Scripts")
    assert profile_problems(sample, tmp_path) == ["unexpected section 'Paths'"]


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


GOOD_DESCRIPTION = "Does a thing. Use when testing."


def sample_skill(
    name: str = "good",
    description: str = GOOD_DESCRIPTION,
    body: str = "See ref.md.\n",
) -> dict[str, str]:
    skill = f"---\nname: {name}\ndescription: {description}\n---\n{body}"
    return {"SKILL.md": skill, "ref.md": "# Ref\n"}


def sample_for(case: str) -> dict[str, str]:
    samples = {
        "name": sample_skill(name="Bad_Name"),
        "long description": sample_skill(description="Use when " + "x" * 1024),
        "tag": sample_skill(description="Does <b>a</b> thing. Use when testing."),
        "when": sample_skill(description="Does a thing."),
        "body": sample_skill(body="See ref.md.\n" + "line\n" * 499),
        "depth": {**sample_skill(), "sub/deep.md": "x\n"},
        "unnamed": sample_skill(body="Nothing.\n"),
        "long reference": {**sample_skill(), "ref.md": "# Ref\n" + "line\n" * 100},
        "second level": {
            **sample_skill(body="See ref.md and other.md.\n"),
            "ref.md": "See other.md.\n",
            "other.md": "# Other\n",
        },
    }
    return samples[case]


CONTENTS_PROBLEM = "good: ref.md is over 100 lines and has no table of contents"

PROBLEM_CASES = [
    ("name", "bad: name is not lowercase letters, digits and single hyphens"
     " of at most 64 characters"),
    ("long description", "good: description over 1,024 characters"),
    ("tag", "good: description has an XML tag"),
    ("when", "good: description does not say when to use the skill"),
    ("body", "good: body of 500 lines or more"),
    ("depth", "good: sub/deep.md is not one level deep"),
    ("unnamed", "good: ref.md is not named in SKILL.md"),
    ("long reference", CONTENTS_PROBLEM),
    ("second level", "good: ref.md names other.md, a second level of reference"),
]  # fmt: skip


def test_a_good_skill_has_no_problems() -> None:
    assert skill_standard_problems("good", sample_skill()) == []


@pytest.mark.parametrize(("case", "problem"), PROBLEM_CASES)
def test_each_standard_check_finds_its_problem(case: str, problem: str) -> None:
    name = "bad" if case == "name" else "good"
    assert skill_standard_problems(name, sample_for(case)) == [problem]


def long_reference(head: str = "", lines: int = 101) -> str:
    return head + "line\n" * (lines - head.count("\n"))


@pytest.mark.parametrize(
    "text",
    [
        long_reference("Some contents in prose.\n"),
        long_reference("x\n" * 20 + "Contents:\n"),
        long_reference("x\n" * 20 + "## Contents\n"),
    ],
)
def test_a_long_reference_without_a_contents_line_in_its_first_20_lines_is_found(
    text: str,
) -> None:
    files = {**sample_skill(), "ref.md": text}
    assert skill_standard_problems("good", files) == [CONTENTS_PROBLEM]


@pytest.mark.parametrize(
    "text",
    [
        long_reference("Contents:\n"),
        long_reference("# Ref\n\n## Contents\n"),
        long_reference("x\n" * 19 + "Contents:\n"),
    ],
)
def test_a_long_reference_with_contents_in_its_first_20_lines_has_no_problem(text: str) -> None:
    files = {**sample_skill(), "ref.md": text}
    assert skill_standard_problems("good", files) == []


def test_a_file_name_inside_a_longer_name_is_not_a_second_level() -> None:
    files = {
        **sample_skill(body="See ref.md and other.md.\n"),
        "ref.md": "See another.md and sub-other.md.\n",
        "other.md": "# Other\n",
    }
    assert skill_standard_problems("good", files) == []


def test_skills_exactly_on_the_limits_have_no_problems() -> None:
    description = "Use when " + "x" * (1024 - len("Use when "))
    assert len(description) == 1024
    on_limit = sample_skill(description=description, body="See ref.md.\n" + "line\n" * 498)
    on_limit["ref.md"] = "line\n" * 100
    assert skill_body_lines(on_limit["SKILL.md"]) == 499
    assert skill_standard_problems("good", on_limit) == []
    long_name = "a" * 64
    assert skill_standard_problems(long_name, sample_skill(name=long_name)) == []


def test_a_less_than_sign_that_opens_no_tag_is_not_an_xml_tag() -> None:
    files = sample_skill(description="Use when a < 2 and b > 1.")
    assert skill_standard_problems("good", files) == []


@pytest.mark.parametrize("name", ["a" * 65, "-lead", "trail-", "dou--ble"])
def test_a_name_off_the_form_is_found(name: str) -> None:
    assert skill_standard_problems(name, sample_skill(name=name)) == [
        f"{name}: name is not lowercase letters, digits and single hyphens of at most 64 characters"
    ]


@pytest.mark.parametrize("body", ["See xref.md.\n", "See ref.mdx.\n", "See ref.md.orig.\n"])
def test_a_reference_named_only_inside_a_longer_name_is_not_named(body: str) -> None:
    files = sample_skill(body=body)
    assert skill_standard_problems("good", files) == ["good: ref.md is not named in SKILL.md"]


@pytest.mark.parametrize("body", ["See ref.md.\n", "See `ref.md`.\n", "See ref.md"])
def test_a_reference_ending_a_sentence_or_in_backticks_is_named(body: str) -> None:
    assert skill_standard_problems("good", sample_skill(body=body)) == []


def test_skill_folder_files_are_keyed_by_relative_posix_path(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / "SKILL.md").write_text("top", encoding="utf-8")
    (tmp_path / "sub" / "deep.md").write_text("é", encoding="utf-8")
    (tmp_path / "sub" / "bin.dat").write_bytes(b"a\xff\xfeb")
    assert skill_folder_files(tmp_path) == {
        "SKILL.md": "top",
        "sub/bin.dat": "a" + "\N{REPLACEMENT CHARACTER}" * 2 + "b",
        "sub/deep.md": "é",
    }


# --- the repository ------------------------------------------------------------


def skill_files() -> dict[str, str]:
    return {p.parent.name: p.read_text(encoding="utf-8") for p in sorted(SKILLS.glob("*/SKILL.md"))}


def test_every_skill_has_a_name_and_description_and_no_tools() -> None:
    for name, text in skill_files().items():
        keys = frontmatter(text)
        assert keys.get("name") == name, name
        assert keys.get("description"), name
        assert skill_tool_problems(name, text) == []


def test_every_skill_meets_the_standard() -> None:
    problems: list[str] = []
    for root in (SKILLS, DOMAIN_SKILLS):
        for folder in sorted(p.parent for p in root.glob("*/SKILL.md")):
            problems += skill_standard_problems(folder.name, skill_folder_files(folder))
    assert problems == []


def test_every_domain_skill_name_is_its_folder() -> None:
    wrong = [
        f"{p.parent.name}: name is not the folder name"
        for p in sorted(DOMAIN_SKILLS.glob("*/SKILL.md"))
        if frontmatter(p.read_text(encoding="utf-8")).get("name") != p.parent.name
    ]
    assert wrong == []


def test_no_skill_holds_the_literal_arguments_placeholder() -> None:
    """Claude Code replaces the text `$ARGUMENTS` in a skill body when it loads the skill."""
    assert [name for name, text in skill_files().items() if "$ARGUMENTS" in text] == []


def test_agents_name_only_existing_skills_and_every_skill_is_used() -> None:
    skills = set(skill_files())
    texts = {p.stem: p.read_text(encoding="utf-8") for p in AGENTS.glob("*.md")}
    assert [p for name, text in texts.items() for p in skills_form_problems(name, text)] == []
    used = {s for text in texts.values() for s in skills_used(text)}
    lifecycle = lifecycle_text()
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
    lifecycle = lifecycle_text()
    assert "`effort-estimation`" in lifecycle
    assert "`risk-assessment`" in lifecycle
    assert re.search(r"^Size: .*\bEstimate: ", lifecycle, re.MULTILINE)
    assert re.search(r"^Risks: ", lifecycle, re.MULTILINE)


def test_the_subject_matter_expert_has_the_read_only_and_web_tools_and_two_skills() -> None:
    keys = frontmatter((AGENTS / "subject-matter-expert.md").read_text(encoding="utf-8"))
    tools = {t.strip() for t in keys.get("tools", "").strip("[]").replace(",", " ").split()}
    assert tools == {"Read", "Grep", "Glob", "WebSearch", "WebFetch"}
    assert keys.get("model") == "opus"
    assert keys.get("effort") == "medium"
    text = (AGENTS / "subject-matter-expert.md").read_text(encoding="utf-8")
    assert skills_of(text) == ["findings-format", "work-record"]


def test_the_subject_matter_expert_cites_the_domain_skills_key_and_names_no_skill() -> None:
    text = (AGENTS / "subject-matter-expert.md").read_text(encoding="utf-8")
    names = sorted(p.parent.name for p in DOMAIN_SKILLS.glob("*/SKILL.md"))
    assert names, "the domain-skills folder holds no skill"
    assert "(map: domain skills)" in text
    assert [n for n in names if n in text] == []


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
