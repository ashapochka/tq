# Research: best-of-breed skills for the team (B-143)

Private page: https://claude.ai/artifact/Rigv8ZTUcfMhuzk6NnPcwv (private to the user).

The research of research-team-skills, 2026-12-07: two sourced surveys (area A: skills that create, review, manage and improve skills; area B: skills for the team's tasks), a comparison with the project's 20 skills, 5 commands and 11 agents, and the Lead's ranked proposal. The user picks at G2; each pick becomes a backlog item for a later change.

## Area A candidates: creating, reviewing, managing and improving skills

From the `stack-evaluator` run (opus / high), 2026-12-07. Every source fetched 2026-12-07; "undated" means the page carries no date.

### The standard today (the yardstick)

- **Format** (agentskills.io specification): a skill is a folder with `SKILL.md` (YAML frontmatter) and optional `scripts/`, `references/`, `assets/`. Required: `name` (1-64 chars, lowercase a-z, 0-9 and hyphens, no leading, trailing or doubled hyphen, equal to the folder name) and `description` (1-1024 chars: what it does and when to use it). Optional: `license`, `compatibility` (at most 500 chars), `metadata` (string to string), `allowed-tools` (experimental).
- **Anthropic's additions** (best-practices page): no XML tags in name or description; the name contains neither "anthropic" nor "claude"; descriptions in the third person.
- **Progressive disclosure:** about 100 tokens of name and description load at start; the body loads on activation and should stay under 500 lines and about 5,000 tokens; other files load on demand, one level deep from `SKILL.md`; a reference file over 100 lines starts with a table of contents.
- **Scripts:** prefer scripts for deterministic steps, and say whether a script is to be run or read.
- **Claude Code** (its skills docs, which mention v2.1.335): adds `when_to_use`, `disable-model-invocation`, `user-invocable`, `context: fork`, `agent`, `model`, `effort`, `hooks`, `paths`, `arguments` and `disallowed-tools`. `name` is optional and defaults to the folder name. Claude Code ignores unknown fields, but claude.ai and the Skills API reject a field the spec lacks. In the listing, `description` plus `when_to_use` is cut at 1,536 chars, the whole listing gets 1% of the context window, and the least-used skills' descriptions are dropped first. Slash commands now count as skills. After compaction, only the first 5,000 tokens of each invoked skill come back, within 25,000 tokens in all.
- **Subagents** (Claude Code subagents docs): `name` and `description` are required; `tools`, `model`, `skills`, `memory`, `hooks` and others are optional. A startup warning shows when all agent descriptions together pass 15,000 tokens.
- **The sources disagree on how to word a description:** third person (Anthropic's platform guide), imperative and "pushy" (agentskills.io), or "Use when…" with trigger conditions only and never a workflow summary (superpowers).

### Candidates

| Candidate | Publisher | Source URL | Source date | License | What it does | Standard conformance | Relevance | Endorsement |
|---|---|---|---|---|---|---|---|---|
| Agent Skills specification | agentskills (started by Anthropic, now an open standard) | https://agentskills.io/specification | undated | Docs only (repo: code Apache-2.0, docs CC-BY-4.0) | Defines the format, field rules, progressive disclosure and validation | It is the standard | High: the yardstick | Anthropic origin; about 28k GitHub stars; Claude Code docs link to it |
| Skill authoring best practices | Anthropic | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices | undated | Docs only | Conciseness, degrees of freedom, naming, descriptions, patterns, evals first, a checklist (at least 3 evals; test with Haiku, Sonnet and Opus) | Authoritative | High | Anthropic, primary |
| Claude Code Skills docs | Anthropic | https://code.claude.com/docs/en/skills | undated (mentions v2.1.335) | Docs only | Claude Code fields, scopes, live reload, listing budget, troubleshooting, `/skill-doctor`, `skillOverrides` | Authoritative for Claude Code | High: the team's runtime | Anthropic, primary |
| Claude Code subagents docs | Anthropic | https://code.claude.com/docs/en/sub-agents | undated | Docs only | Agent frontmatter, writing descriptions ("use proactively"), limiting tools, version control | Authoritative for agents | High: makers and checkers | Anthropic, primary |
| agentskills.io skill-creation guides (best practices, optimizing descriptions, evaluating) | agentskills | https://agentskills.io/skill-creation/evaluating-skills ; …/optimizing-descriptions ; …/best-practices | undated | Docs only (CC-BY-4.0 per the repo; unverified that it covers these pages) | Eval format (`evals/evals.json`), runs with and without the skill, assertions, `benchmark.json`, trigger evals, a train/validation split, "gotchas" sections | Conforms | Very high: the clearest method for testing skills | Linked from the Claude Code docs |
| skill-creator | Anthropic | https://github.com/anthropics/skills/tree/main/skills/skill-creator (also the plugin `skill-creator@claude-plugins-official`) | blog 2026-03-03; LICENSE 2026 | Apache-2.0 | Captures intent, drafts the skill, writes 2-3 evals, runs each with and without the skill in parallel subagents, grades with grader, blind A/B comparator and analyzer agents, benchmarks with variance, shows an HTML viewer, tunes the description on about 20 trigger queries with a held-out split | Conforms (no `license` field, which is optional) | Very high | Anthropic; recommended in the Claude Code docs; the blog reports better triggering on 5 of 6 public skills |
| `claude plugin eval` | Anthropic (Claude Code CLI) | https://code.claude.com/docs/en/plugin-evals | undated (v2.1.269 or later) | Part of Claude Code | Runs eval cases with and without a plugin; six grader types, including the free `tool_used: Skill` trigger check; HTML report, CI gating, pinned models, a cost cap | n/a (a tool) | High for CI regression tests; it targets plugins and its workspace loads no project `.claude/`, so project skills would likely need packaging as a plugin (unverified) | Anthropic, primary |
| `claude plugin validate`, `/skill-doctor`, `skillOverrides` | Anthropic (Claude Code) | https://code.claude.com/docs/en/skills | undated (v2.1.233 and v2.1.252 or later) | Part of Claude Code | Validate finds frontmatter that does not parse; `/skill-doctor` reports each skill's context cost and flags never-invoked skills; `skillOverrides` sets a skill to on, name-only, user-invocable-only or off | n/a | High for pruning | Anthropic, primary |
| skills-ref | agentskills | https://github.com/agentskills/agentskills/tree/main/skills-ref | undated | Apache-2.0 | `validate`, `read-properties` and `to-prompt` against the spec | It is the reference validator | Medium: its README says "for demonstration purposes only" | Linked from the spec |
| plugin-dev (skill-development, agent-development, command-development) | Anthropic | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev | v0.1.2, release date not shown | MIT | Seven skills on writing skills, agents, commands, hooks and plugins, plus agent-creator and plugin-validator agents | Conforms per its README (files not read) | Medium-high: covers agents and commands too | Anthropic official marketplace |
| superpowers `writing-skills` | Jesse Vincent (obra), community | https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md | undated | MIT | Test-first for skills: watch a subagent fail without the skill, write the skill, close loopholes; pressure scenarios for discipline rules; at least 5 runs per wording with a no-guidance control | Name and description conform; its "Use when…" wording differs from Anthropic's third-person advice | High for process and discipline skills | About 334k stars (page figure, 2026-12-07); no vendor endorsement |
| Codex skill-creator | OpenAI | https://developers.openai.com/codex/skills | undated | unverified | Built-in skill that writes skills in the same `SKILL.md` format | Same format | Low-medium: shows the format works across vendors | OpenAI, primary |

Context, not candidates: Anthropic's "Equipping agents for the real world with Agent Skills" (anthropic.com/engineering, 2025-10-16) and "Improving skill-creator" (claude.com/blog, 2026-03-03).

### What the sources agree a healthy skill set does

1. **Evals first, against a baseline:** no skill or the previous version, at least 3 realistic cases, only assertions that tell the two apart (Anthropic best practices; agentskills.io evaluating-skills; superpowers writing-skills).
2. **Test triggering apart:** about 20 should-trigger and should-not-trigger queries with near-misses, about 3 runs each, a 60/40 train/validation split (agentskills.io optimizing-descriptions; skill-creator).
3. **Lean skills:** add only what the model lacks, give a default rather than a menu, explain the why, cut instructions when pass rates stop improving; rules that must always hold belong in hooks (agentskills.io best-practices; Claude Code skills troubleshooting).
4. **Prune on evidence:** every listed skill costs context on every turn; find never-invoked skills with `/skill-doctor`, set them to name-only or off, retire a skill once the base model passes its evals without it (Claude Code skills docs; skill-creator blog).
5. **Version and review:** commit skills and agents; blind-compare a revised skill with the old one before committing; rerun benchmarks after a model update; audit outside skills before installing (Claude Code subagents docs; skill-creator blog; Anthropic engineering blog).

Not verified: the dates of the undated pages; whether `claude plugin eval` can test unpackaged project skills; plugin-dev's validator agents' names; a "skill-reviewer" agent in Anthropic's repository; the Codex skill-creator's license; the latest superpowers release; whether CC-BY-4.0 covers the agentskills.io guides. Star counts are page figures of 2026-12-07.

## Area B candidates: skills for the team's tasks

From the `stack-evaluator` run (opus / high), 2026-12-07. Sources searched: Anthropic's repositories (anthropics/skills, anthropics/claude-plugins-official with its marketplace.json, anthropics/knowledge-work-plugins), the skill authoring best practices, community repositories, and the Tessl and skills.sh registries. Every page was read 2026-12-07; "not shown" means the page showed no date. Conformance is judged against Anthropic's best practices (area A).

| Candidate | Publisher | Source URL | Source date | License | What it does | Standard conformance | Relevance (task) | Endorsement |
|---|---|---|---|---|---|---|---|---|
| gherkin-from-stories | testland (community "reviewed QA" marketplace) | https://github.com/testland/qa (Tessl: tessl.io/registry/testland/gherkin-from-stories) | v1.7.6, about 2026-11-10 | MIT (repo) | Turns stories, acceptance criteria or specs into `.feature` files: declarative steps, Scenario Outlines, flags hidden preconditions, an ATDD mode with `@AC-X.Y` tags and a traceability table; writes no step code | Good: lean, 3 reference files; Tessl quality 92% | Specs and scenarios | Community; Tessl score; not in Anthropic's marketplace |
| test-driven-development (Superpowers) | Jesse Vincent (obra) | https://github.com/obra/superpowers/tree/main/skills/test-driven-development | not shown | MIT | Strict red, green, refactor: no production code before a failing test seen failing for the expected reason; then the full suite | Partial: the description says only when, not what; about 230 lines, 1 reference file | Test-first; partly proving tests can fail | Listed in Anthropic's official plugin marketplace |
| tdd | Matt Pocock | https://github.com/mattpocock/skills (skills/engineering/tdd) | not shown | MIT | Vertical slices, failing test first, tests only through agreed public seams, test anti-patterns; refactoring left to review | Good: what and when; about 50 lines, 2 reference files | Test-first | Listed in Anthropic's official marketplace ("mattpocock-skills") |
| pr-review-toolkit | Anthropic | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit | not shown | MIT (plugin LICENSE) | Six review agents: code-reviewer (scores 0-100), pr-test-analyzer (behavioral coverage gaps), silent-failure-hunter, comment-analyzer, type-design-analyzer, code-simplifier | Not a skill: plugin subagents; well scoped | Code review of a diff | Anthropic |
| requesting-code-review (Superpowers) | Jesse Vincent (obra) | https://github.com/obra/superpowers/tree/main/skills/requesting-code-review | not shown | MIT | Sends a fresh reviewer subagent the base and head SHAs and a briefing template; the maker fixes critical and important findings and pushes back with evidence | Partial: when only; about 550 words and a template | Code review; briefing the checker | In Anthropic's marketplace (Superpowers) |
| architecture (engineering plugin) | Anthropic | https://github.com/anthropics/knowledge-work-plugins/tree/main/engineering/skills/architecture | not shown | Apache-2.0 at repo level (no license file in the plugin folder; unverified) | Creates or evaluates an ADR: status, context, decision, an options table (complexity, cost, scalability, familiarity), trade-offs, consequences, follow-ups | Good: what and when; about 100 lines; uses `argument-hint`; generic, enterprise-leaning | Architecture review, ADRs | Anthropic |
| documentation-and-adrs | Addy Osmani | https://github.com/addyosmani/agent-skills/tree/main/skills/documentation-and-adrs | not shown | MIT | Records the why, follows the project's ADR convention, supersedes and never deletes, checks docs for drift from the code | Fair: what and when; about 330 lines in one file | ADRs, docs in step with code | Well-known practitioner; not seen in Anthropic's marketplace (unverified) |
| exploratory-testing | testland | https://github.com/testland/qa (Tessl: tessl.io/registry/testland/exploratory-testing) | v1.0.7, about 2026-12-05 | MIT (repo) | Session-based test management: "Explore X with Y to discover Z" charters, 60-90 minute sessions, session sheets, tours, heuristics such as SFDPOT, a PROOF debrief, a review checklist; not tied to web apps | Good: routes to 9 reference files; Tessl quality 91%, overall 93; Snyk scan passed | Exploratory QA of a command-line program | Community; Tessl scores |
| cli-guidelines | mildtomato | https://github.com/mildtomato/agent-skills | first seen 2026-01-30 (skills.sh) | MIT (repo); its fit with clig.dev's CC BY-SA 4.0 unverified | clig.dev's rules in 13 priority categories (basics, help, output, errors, arguments, signals, …); exit codes and stdout/stderr coverage unverified | Unverified (files not seen) | Command-line UX | Weak: 25 installs; 3 security scans passed |
| progressive-estimation | Enreign (Stanislav Shymanskyi) | https://github.com/Enreign/progressive-estimation | listing 2026-03-10 (mirror); no release | MIT | Three-point (PERT) estimates for human, hybrid and agent work; calibrates against actuals (PRED(25), bias detection) | Fair: phase reference files, evals and tests; the mirror's description lacks "use when" and adds non-standard fields; README says "Early Development" | Effort estimation | Community |
| retro | Matt Pocock | https://github.com/mattpocock/skills (skills/engineering/retro) | not shown | MIT | Retro on a coding session: ranks improvements to the agent's environment (checks, standards, AGENTS.md size, tooling) and sends mechanical rules to deterministic checks | Fair: `disable-model-invocation: true`; description says only what; about 75 lines | Retros, team learning | Anthropic marketplace listing (mattpocock-skills) |
| doc-coauthoring | Anthropic | https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring | not shown | Unverified: the README says many skills are Apache 2.0; the folder has no LICENSE file | Three phases: gather context, refine section by section, then a reader test in which a fresh Claude instance checks the document works for its readers; covers proposals, specs and decision docs | Good: what and when; one file | Drafting records, proposals, reports | Anthropic |

Also considered, not listed: Anthropic's `code-review` plugin (needs GitHub pull requests and `gh`; fits a local diff less well); Anthropic's `engineering/code-review` and `testing-strategy` skills (generic; no TDD or mutation testing); Anthropic's `feature-dev` plugin (agents, not skills); Anthropic's `skill-creator` (area A).

### Tasks with no good candidate

- **Proving tests can fail (mutation checks):** nothing from a vendor; community ones look conceptual (unverified). Superpowers' "watch it fail" is the only strong guidance.
- **Command-line UX:** only small community wrappers of clig.dev, licence fit unverified; clig.dev (CC BY-SA 4.0) is the better primary reference.
- **Effort estimation:** only early-stage community skills.
- **Retros for a team** (not one session's agent environment): only low-adoption community skills.
- **Spec writing:** nothing vendor-grade for requirements with scenarios; Anthropic's product-management `write-spec` (unread) and Addy Osmani's spec-driven-development are shaped like product requirements documents.

Not verified: the license types of the `code-review` and `feature-dev` plugins and of doc-coauthoring; per-plugin licenses in knowledge-work-plugins; whether addyosmani/agent-skills is in Anthropic's marketplace; Tessl scores are the registry's own; most commit dates.

## Comparison

From the `drafter` run, 2026-12-07: facts only, no adoption judged. Counts come from `wc -l` and from byte offsets of `grep -b` over the frontmatter (an ASCII description's bytes equal its characters; the `description: ` prefix, 13 characters, is left out). No web page was fetched; candidate facts are copied from the two tables above.

### Candidates against the project's files

| Candidate | Area | Project file(s) it overlaps | What the candidate does that the project file does not | What the project file does that the candidate does not |
|---|---|---|---|---|
| skill-creator | A | `.claude/skills/prompt-audit/SKILL.md`, `.claude/agents/prompt-auditor.md` (nearest; no skill of the project creates or tunes skills) | Runs each skill with and without it in parallel subagents, grades it, compares old and new blind, benchmarks variance, and tunes the description on about 20 trigger queries with a held-out split | Audits an edit's diff by a rubric (`contradiction`, `unfollowable-step`, `core-leak`, `format-drift`, `stale-reference`, `duplicate-drift`) in a read-only agent; checks project-specific core and adapter rules |
| `claude plugin eval` | A | gap (no eval case, trigger check or CI gate for a skill; grep of `.claude`, `docs`, `STRUCTURE.md` and `tests` finds no `evals.json`) | Runs eval cases with and without a plugin; six grader types, including the free `tool_used: Skill` trigger check; HTML report, CI gating, cost cap | not applicable (no overlapping file); `tests/records/unit/test_team_docs.py` checks agent frontmatter, not triggering |
| `claude plugin validate`, `/skill-doctor`, `skillOverrides` | A | `.claude/settings.local.json` (a `skillOverrides` block exists); `tests/records/unit/test_team_profile.py` (skills: name, description, no tools); `tests/records/unit/test_team_docs.py` (agent frontmatter) | `/skill-doctor` reports each skill's context cost and flags never-invoked skills; validate finds frontmatter that does not parse | `skillOverrides` in `settings.local.json` already sets other skills (for example `doc-coauthoring`: off, `loop`: user-invocable-only); none of the 20 project skills is overridden in the lines read; the team docs test checks agent keys against a documented list, the roster and the guardrails |
| skills-ref | A | `tests/records/unit/test_team_profile.py` (`test_every_skill_has_a_name_and_description_and_no_tools`); `tests/records/unit/test_team_docs.py` (agents) | `validate`, `read-properties` and `to-prompt` against the agentskills.io spec (a demonstration tool per its README): the description limit, XML tags, the name rules | The skill test checks that `name` equals the folder, a description exists and no skill carries tools (ADR-17); the team docs test checks the agents' frontmatter keys, roster agreement and tier guardrails, which skills-ref does not know |
| plugin-dev (skill-, agent-, command-development) | A | `.claude/agents/*.md` (11), `.claude/commands/*.md` (5), `.claude/skills/*/SKILL.md` (20), `.claude/agents/prompt-auditor.md` | Seven skills on writing skills, agents, commands, hooks and plugins; agent-creator and plugin-validator agents | Project-specific lanes (hook-enforced write lanes of makers), roster tiers and a prompt-audit rubric tied to the team's own tests |
| superpowers `writing-skills` | A | `.claude/skills/prompt-audit/SKILL.md`; `.claude/skills/tdd-red-green/SKILL.md` | Test-first for skills: watch a subagent fail without the skill, write the skill, close loopholes; at least 5 runs per wording with a no-guidance control | `tdd-red-green` applies test-first to code only; `prompt-audit` reviews an instruction diff as a reader would and has no run of the instruction by an agent |
| Codex skill-creator | A | as skill-creator: nearest `prompt-audit` (no project skill creates skills) | A built-in skill that writes a skill in the same `SKILL.md` format (OpenAI) | not applicable (no overlapping file) |
| Agent Skills standard and Anthropic best practices (docs) | A | all 20 `.claude/skills/*/SKILL.md` (table below); `.claude/agents/*.md`; `.claude/commands/*.md` | Name, description, size and one-level-reference rules; evals first against a baseline; trigger tests; pruning on evidence | Skills are bound to the team's roles through agents' `skills:` lists, the roster and the lessons record (L-n); the standard has no such link |
| gherkin-from-stories | B | `.claude/skills/spec-writing/SKILL.md`; `CLAUDE.md` (three test layers) | Turns stories or specs into `.feature` files: declarative steps, Scenario Outlines, flags hidden preconditions, `@AC-X.Y` tags with a traceability table | `spec-writing` writes the requirement and its scenarios (SHALL, one test each, negative and boundary cases, unique names as the traceability key); scenarios become tests under a traceability script |
| test-driven-development (Superpowers) | B | `.claude/skills/tdd-red-green/SKILL.md`; `.claude/skills/mutation-spot-check/SKILL.md` | Strict red, green, refactor with no production code before a failing test; about 230 lines and 1 reference file | `tdd-red-green` splits the steps among test engineer, Lead and makers by lane, requires hermetic tests and exact counts, and allows a passing boundary guard shown red by a mutation |
| tdd (Pocock) | B | `.claude/skills/tdd-red-green/SKILL.md` | Vertical slices, tests only through agreed public seams, test anti-patterns | Names the layers by the project's rules, the lane split and the rule that a scenario is never edited to pass a test |
| pr-review-toolkit | B | `.claude/agents/code-reviewer.md`; `.claude/skills/review-checklist/SKILL.md` | Six separate review agents (code-reviewer scoring 0-100, pr-test-analyzer, silent-failure-hunter, comment-analyzer, type-design-analyzer, code-simplifier) | One read-only reviewer on opus / high with a checklist (correctness, error paths, contract, tests, readability, rules, security), mutation proposals, and the findings format shared with the other reviewers |
| requesting-code-review (Superpowers) | B | `.claude/agents/code-reviewer.md`; `.claude/skills/change-lifecycle/SKILL.md` (its brief to agents) | Sends a fresh reviewer the base and head SHAs with a briefing template; the maker pushes back with evidence | The reviewer's prompt is fixed by the agent file (change name, base commit, diff path, contract paths); no opinion of the code is passed; findings are triaged by severity under a policy |
| architecture (engineering plugin) | B | `.claude/skills/architecture-decisions/SKILL.md`; `.claude/agents/solution-architect.md` | An ADR template with an options table scored on complexity, cost, scalability and familiarity | Facts with sources separated from hypotheses, a ban on invented history, supersede-never-rewrite, fitness tests for a rule, and conformance review of accepted decisions |
| documentation-and-adrs | B | `.claude/skills/architecture-decisions/SKILL.md`; `.claude/skills/docs-sync/SKILL.md` | Checks docs for drift from the code; follows the project's ADR convention; about 330 lines in one file | `docs-sync` lists what a change must update (user docs, package tree, conventions, decisions, backlog, defect log) and makes a missing update a finding |
| exploratory-testing | B | `.claude/skills/exploratory-testing/SKILL.md`; `.claude/agents/qa-engineer.md` | Session-based management: 60-90 minute sessions, session sheets, tours, SFDPOT heuristics, a PROOF debrief; 9 reference files | Charter line, corner-case heuristics for a command-line product, minimal repro, defect format with crash / wrong / rough severities, a QA runner that never touches real data, and a scope limited to named gaps for the haiku tier (L-52) |
| cli-guidelines | B | `.claude/skills/cli-ux-heuristics/SKILL.md`; `.claude/agents/ux-reviewer.md` | clig.dev's rules in 13 categories (exit codes and stdout/stderr coverage unverified) | Seven finding categories (message-clarity, consistency, output-shape, streams-and-exits, safety, discoverability, prompts) that the UX reviewer reports in the shared findings format; project wording conventions come first |
| progressive-estimation | B | `.claude/skills/effort-estimation/SKILL.md` | Three-point (PERT) estimates; calibrates against actuals (PRED(25), bias detection) | Size from counted drivers, a cost and time range from the three closest past changes in the estimates record, an estimate on every backlog item and plan row, and a comparison with actuals at acceptance |
| retro (Pocock) | B | `.claude/skills/team-retro/SKILL.md` | A retro on one coding session that ranks improvements to the agent's environment and sends mechanical rules to deterministic checks | A multi-change retro over the cost ledger: per-agent runs, cost, findings accepted, dismissed and escaped; tier rules inside roster guardrails; the lessons record; a grooming at the end |
| doc-coauthoring | B | `.claude/agents/drafter.md`; `.claude/skills/spec-writing/SKILL.md` | Three phases ending in a reader test by a fresh Claude instance | The drafter writes records in a hook-enforced lane from content the Lead decides and never adds scope; the Anthropic skill of this name is set `off` in `.claude/settings.local.json` |

### Project skills against the standard

All 20 skills have exactly two frontmatter fields (`name`, `description`), a folder holding only `SKILL.md` (`find` lists no other file), no `<` or `>` in a description, and no "anthropic" or "claude" in a name. Every `name` equals its folder name. The description limit is 1,024; the longest is 480. Because no skill has a reference file, the one-level and table-of-contents points do not apply.

| Skill | Lines | `name` = folder | Description chars | What and when | Person | Other fields | Reference files | Notes |
|---|---|---|---|---|---|---|---|---|
| architecture-decisions | 50 | yes | 214 | yes | other (noun phrase, then imperative "Use when") | none | none | none |
| architecture-design | 44 | yes | 252 | yes | other | none | none | none |
| architecture-evaluation | 70 | yes | 335 | yes | other | none | none | none |
| architecture-views | 50 | yes | 300 | yes | other | none | none | none |
| build-and-environment | 60 | yes | 327 | yes | other | none | none | none |
| change-lifecycle | 619 | yes | 480 | yes | other | none | none | body is 619 lines, over the 500-line limit by 119 |
| cli-ux-heuristics | 45 | yes | 195 | yes | other | none | none | none |
| diff-first-reading | 38 | yes | 214 | yes | other | none | none | none |
| docs-sync | 26 | yes | 174 | yes | other | none | none | none |
| effort-estimation | 85 | yes | 347 | yes | other | none | none | none |
| exploratory-testing | 57 | yes | 182 | yes | other | none | none | none |
| findings-format | 61 | yes | 183 | yes | other | none | none | none |
| mutation-spot-check | 42 | yes | 165 | what only (the last sentence says who acts, not when to use it) | other | none | none | none |
| prompt-audit | 61 | yes | 316 | yes | other | none | none | none |
| review-checklist | 53 | yes | 185 | yes | other | none | none | none |
| risk-assessment | 64 | yes | 307 | yes | other | none | none | none |
| spec-writing | 48 | yes | 172 | yes | other | none | none | none |
| tdd-red-green | 44 | yes | 177 | yes | other | none | none | none |
| team-retro | 93 | yes | 252 | yes | other | none | none | none |
| work-record | 36 | yes | 163 | yes | other | none | none | none |

Person: every description opens with a noun phrase ("How to...", "What to check...", "The ... loop") and its second sentence is an imperative-form "Use ..."; none is written in the third person with a verb ("Reviews...") and none in the first or second person. The Lead's reading: Anthropic's "third person" rule guards against first and second person ("I can help you", "You can use this"), which none uses, and the sources disagree on the wording anyway (Area A); the form is acceptable as it is.

### Commands and agents against the standard

Commands (5). All five have `description`, `argument-hint` and `allowed-tools`; none has `name`. A skill of the same name exists for none of them (no skill folder is called `architect`, `deliver`, `qa`, `spec-review` or `stack`).

| Command | Lines | Frontmatter fields | Note |
|---|---|---|---|
| architect | 53 | description, argument-hint, allowed-tools | has a description; no skill of that name |
| deliver | 29 | description, argument-hint, allowed-tools | has a description; no skill of that name |
| qa | 47 | description, argument-hint, allowed-tools | has a description; no skill of that name |
| spec-review | 79 | description, argument-hint, allowed-tools | has a description; no skill of that name |
| stack | 20 | description, argument-hint, allowed-tools | has a description; no skill of that name |

Agents (11). All have `name`, `description`, `tools`, `model`, `effort` and `skills:`; five also have `hooks` (devops-engineer, drafter, qa-engineer, software-engineer, test-engineer). All descriptions are third person and say what and when ("Read-only; use via ..."). Every skill an agent lists exists as a folder.

| Agent | Lines | Description chars | `tools` | `model` / `effort` | `skills:` | Note |
|---|---|---|---|---|---|---|
| code-reviewer | 66 | 282 | Read, Grep, Glob | opus / high | findings-format, review-checklist, mutation-spot-check, docs-sync, diff-first-reading, work-record | none |
| devops-engineer | 170 | 418 | Read, Grep, Glob, Bash, Write, Edit | sonnet / medium | tdd-red-green, review-checklist, findings-format, build-and-environment, work-record | `hooks` present |
| drafter | 102 | 340 | Read, Grep, Glob, Bash, Write, Edit | sonnet / medium | spec-writing, work-record | `hooks` present |
| prompt-auditor | 49 | 389 | Read, Grep, Glob | opus / high | findings-format, prompt-audit, diff-first-reading, work-record | none |
| qa-engineer | 119 | 256 | Read, Grep, Glob, Bash, Write, Edit | haiku / high | findings-format, exploratory-testing, work-record | `hooks` present |
| software-engineer | 117 | 271 | Read, Grep, Glob, Bash, Write, Edit | sonnet / medium | tdd-red-green, review-checklist, findings-format, work-record | `hooks` present |
| solution-architect | 115 | 278 | Read, Grep, Glob | opus / medium | findings-format, architecture-decisions, diff-first-reading, work-record | none |
| spec-reviewer | 67 | 275 | Read, Grep, Glob | opus / medium | findings-format, spec-writing, diff-first-reading, work-record | none |
| stack-evaluator | 63 | 235 | Read, Grep, Glob, WebSearch, WebFetch | opus / high | architecture-decisions, work-record | none |
| test-engineer | 114 | 286 | Read, Grep, Glob, Bash, Write, Edit | sonnet / low | tdd-red-green, findings-format, work-record | `hooks` present |
| ux-reviewer | 50 | 312 | Read, Grep, Glob | opus / medium | findings-format, cli-ux-heuristics, diff-first-reading, work-record | none |

Sum of the 11 agents' descriptions: 3,342 characters, about 836 tokens at 4 characters a token, against the 15,000-token startup warning (about 5.6% of it).

Gaps: none of the 9 Area B tasks lacks a project file as a near neighbour; the Area B section's "Tasks with no good candidate" (mutation checks, command-line UX, effort estimation, team retros, spec writing) each have a project skill (`mutation-spot-check`, `cli-ux-heuristics`, `effort-estimation`, `team-retro`, `spec-writing`). The Area A gaps are an eval or trigger test of a skill (no project file) and a skill that creates skills (the nearest, `prompt-audit`, audits an edit); a skill-frontmatter check exists (`test_team_profile.py`: name, description, no tools) but not for the standard's size and description limits.

## Proposal

The Lead's ranked proposal, 2026-12-07 (design D3). You pick at G2; each pick becomes a
backlog item for a later change, placed at the next grooming. Within the harness budget
(L-46), modifying beats adding: no proposal adds a skill, an agent or a command.

**Sources checked by the Lead** (the top-ranked entries): the agentskills.io specification
states, verbatim, "Keep your main `SKILL.md` under 500 lines" and a body of "< 5000 tokens
recommended", with reference files "one level deep". The Claude Code skills page's
re-attach rule after compaction (the first 5,000 tokens of each invoked skill, 25,000 in
all) and `/skill-doctor` were confirmed from a summary of the page (it is long), in
agreement with both research runs. The estimates figures below come from the estimates
record.

| Rank | Action | Project file, or the practice adopted | Why, with its source | Estimate |
|---|---|---|---|---|
| 1 | modify | `change-lifecycle` (skill): keep the core flow in `SKILL.md` under 500 lines and about 5,000 tokens; move the G2 report template, CLOSE, LEARN and GROOM, and the findings policy's detail to reference files one level deep, each loaded when its phase starts | The skill is 619 lines and 45 KB, about 11,000 tokens: twice the standard's body (agentskills.io specification). After compaction Claude Code keeps only its first 5,000 tokens (Claude Code skills docs), which end in INTAKE, so a long Lead session loses BUILD to CLOSE. The split follows the rule `team-retro` step 5 already sets (a skill whose growth raised its loaders' cost is split by kind of work, RK-25). The saving per call is small: about 11,000 of the roughly 220,000 tokens a Lead call re-reads (B-128's figure), about 5%, and the reference files still load once their phases start; the gain is mainly the compaction rule | medium, $10-20, 40-80 min (comparables lessons-into-skills $13.87, add-architecture-method-skills $15.49; two tests read its sections) |
| 2 | modify | Extend `test_every_skill_has_a_name_and_description_and_no_tools` in `tests/records/unit/test_team_profile.py` (today: `name` equals its folder, a description exists, no `allowed-tools`) with the standard's other points: `description` at most 1,024 characters and no XML tags, body at most 500 lines, references one level deep with a table of contents in one over 100 lines; add the same points to the `prompt-audit` skill. Fix `mutation-spot-check`'s description, which says what but not when | Rules that must always hold belong in a check, not in prose (agentskills.io best practices; Claude Code skills troubleshooting). The existing check misses the size and description points; the extension would have caught rank 1's size. Lands after rank 1, or the check fails on `change-lifecycle` | small, $3-6, 15-30 min |
| 3 | modify | `effort-estimation` and `team-retro`: at each retro, count how many actuals fell below, inside and above their ranges and the median ratio of actual to the range's middle, and shift the next ranges when the bias holds | Of 42 estimated changes, cost fell below its range 21 times, inside 19 and above 2; time fell below 20 times, inside 16 and above 6. The ranges run high. The calibration idea (bias detection, PRED(25)) comes from progressive-estimation (Enreign, MIT; early development, so the idea only, not the skill) | small, $4-8, 20-40 min |
| 4 | modify (trial) | Evals first for a rewritten skill, in the manner of Anthropic's skill-creator (Apache-2.0): for rank 1, 3 realistic Lead prompts run against the old and the new skill, keeping only assertions that tell them apart; kept as a rule for skill rewrites only if it catches something | All the Area A sources agree that skills are tested against a baseline (Anthropic best practices; agentskills.io evaluating-skills; superpowers writing-skills). The project already does this for one agent: `/spec-review calibrate`. No other skill has an eval (Comparison, Gaps) | small, +$3-8 and +15-30 min on top of rank 1 |
| 5 | modify | `tdd-red-green`: add that a test goes through the code's public interface and never replaces the code's own internals | The project's rules say which outside inputs a test pins (clock, time zone, data folders: `tdd-red-green`, the testing and dates rules) but not that a test never replaces the code's own internals; Matt Pocock's tdd skill (MIT, listed in Anthropic's marketplace) makes it a rule | small, $3-6, 15-30 min |
| 6 | modify | `team-retro` step 5: beside the skills' line counts it already lists, the user runs `/skill-doctor` and the retro records each skill's context cost and the skills never invoked, as evidence for pruning | Prune on evidence: every listed skill costs context on every turn (Claude Code skills docs); step 5 counts lines, but no project record shows which skills go unused | small, $2-4, 10-20 min |
| 7 | modify | `exploratory-testing`: add the SFDPOT heuristic (structure, function, data, platform, operations, time) to "Heuristics for corner cases"; keep the haiku QA engineer's named-gaps limit (L-52) | testland's exploratory-testing (MIT; Tessl quality 91%) gives a heuristic the project skill lacks; the skill already has the same charter form | small, $2-4, 10-20 min |

**Keep as they are** (the candidate adds nothing the team lacks, or costs more than it
gives):

- `spec-writing`: gherkin-from-stories turns stories into feature files; the project's
  scenarios already map one to one to Gherkin scenarios under a traceability check.
- `architecture-decisions` and the `solution-architect`: stronger than Anthropic's
  architecture skill (sourced facts kept apart from guesses, supersede-never-rewrite,
  fitness tests).
- `review-checklist` and the `code-reviewer`: the checklist already asks whether a
  catch-all hides a real bug; pr-review-toolkit's six review agents would multiply the
  review cost for one diff.
- `team-retro`'s method: Matt Pocock's retro covers one session, while the team's covers
  many changes over the cost ledger (rank 6 adds to a step only).
- `cli-ux-heuristics`: only small community wrappers of clig.dev exist; their licence fit
  is unverified.
- The `drafter`: doc-coauthoring's reader test would add a run to every record.
- The descriptions' wording: the sources disagree (Area A), and the project's form says
  what and when in neither the first nor the second person.
- Commands and agents: they conform; the 11 agents' descriptions take about 836 tokens,
  under 6% of the 15,000-token warning.
- `claude plugin eval` and skills-ref: the first needs the skills packaged as a plugin
  (unverified), the second is a demonstration tool; rank 2's test does their job here.

**Delete:** none. Every project skill serves a task, and the evidence on invocations that
pruning needs does not exist yet (rank 6 gathers it).
