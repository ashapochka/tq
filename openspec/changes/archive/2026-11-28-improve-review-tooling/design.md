# Design

## Context

Tooling only: the spec-review command, its candidate script and its records, a new
prompt-audit agent and skill, and the lifecycle's agent briefs. No `src/tq/` code, spec or
user doc changes. Three task groups: the candidate script (software engineer, D1), the
records checks that live in the tests themselves (D2, D3, D8), and the Lead's agents,
skills, command and records (D4 to D9).

## Interview

At PROPOSE (2026-11-28) the user chose:

- **The `no-failure-scenario` heuristic:** drop it. Coverage gaps stay the reviewer's
  judgment while it reads each spec in full.
- **Known and accepted:** one file, `openspec/spec-review-accepted.md`, with entries keyed
  by spec, requirement heading and category. The reviewer is given it and skips matching
  findings. A test flags an entry that no longer points at real spec text. Deferred
  findings still go to `BACKLOG.md`.
- **Prompt audit (B-60):** its own `prompt-auditor` agent (read-only tools, opus / high, a
  roster row) and a `prompt-audit` skill with its checks. No ADR is needed.
- **Calibration (B-09):** write the bar into the spec-review command, run it in this
  change's VERIFY, and run it again whenever the spec reviewer's instructions change.

Assumptions (no question asked):

- Saved reports go in one folder, `docs/reviews/spec-review/`, named by date and scope.
- The calibration counts a finding only at medium or high confidence, on both fixtures.
- Only findings the user declines go into the list. A finding the Lead dismisses inside a
  change does not.
- An agent defined during a session cannot be started by its name until the next
  session (seen in add-builder-agents). This change's own prompt audit therefore runs as a
  general-purpose stand-in on opus / high, told to read and follow the new agent file.
  Corrected during VERIFY: the new `prompt-auditor` became available later in the session,
  and the edited spec reviewer ran its old text in the first calibration. The rule became
  "defined or edited, not yet loaded" with a stand-in that also reads the skills and
  keeps the tools line, and no stand-in for an agent with hooks (prompt audit F-01, F-02).

## Decisions

### D1 Candidate script without `no-failure-scenario` (software engineer)

`scripts/spec_review_candidates.py` drops `FAILURE`, `without_failure_scenario` and the
`no-failure-scenario` section. The report's headings become exactly these, in this order:

```
## negative-only-outcome
## implementation-term
## terminology
## sizes
## archives-since-last-review
```

The module docstring's list loses "requirements without a failure scenario". Nothing else
changes: same options, same lines and the same `none` for an empty section.

Tests (`tests/unit/test_spec_review_candidates.py`): a new test asserts that the report's
headings are exactly the five above, in order, on the seeded fixture. It is red today
because `no-failure-scenario` is printed. `test_requirements_without_a_failure_scenario_are_flagged`
is removed, and the clean-spec test drops that heading from its tuple.

### D2 The known-and-accepted list (Lead writes the file; test engineer the check)

`openspec/spec-review-accepted.md` (OpenSpec's validator ignores a Markdown file at the
`openspec/` root; checked at PROPOSE):

```
# Spec review: known and accepted

Findings of the spec reviewer that the user declined: the spec is right as it is. The
spec reviewer is given this file and does not report a finding with the same spec,
requirement and category as an entry. The Lead adds an entry when the user declines a
finding (the spec-review command, step 4); a deferred finding becomes a backlog item
instead. `tests/unit/test_spec_review_records.py` checks every entry: its spec and
requirement must exist, and its quote must still stand in that requirement, so an entry
whose text was rewritten fails the gates until it is removed or renewed.

## Entries

No entry yet.
```

An entry, under `## Entries` (the "No entry yet." line is removed when the first one is
added):

```
### A-01 <short title>
- spec: `openspec/specs/<capability>/spec.md`
- requirement: <the heading text after "Requirement: ", or "whole spec">
- category: <one of the spec reviewer's eight categories>
- quote: "<exact text from that requirement, or from anywhere in the spec for whole spec>"
- reason: <why the user accepts it, in the user's words where given>
- declined: YYYY-MM-DD, `docs/reviews/spec-review/<report>.md` F-nn
```

The checker `accepted_problems(text: str, root: Path) -> list[str]` lives in
`tests/unit/test_spec_review_records.py`, like the plan test. It returns one problem string
per broken rule, each naming the entry ID:

1. Entry headings are `### A-nn <title>`, numbered from A-01 with none skipped or repeated.
   Every heading line after `## Entries` counts as an entry heading, so a malformed one is
   reported, not skipped (corrected during apply, code review F-06).
2. Each entry has exactly the six fields above, in that order.
3. `spec` is a backticked `openspec/specs/<lowercase-name>/spec.md` that exists under
   `root` (corrected during apply, code review F-04).
4. `requirement` is `whole spec` or the text of a `### Requirement: <text>` heading in
   that spec.
5. `category` is one of `CATEGORIES`: `vacuous-scenario`, `implementation-leak`,
   `overlap-or-contradiction`, `cohesion`, `coverage-gap`, `ambiguous-wording`,
   `terminology-drift`, `stale-purpose`.
6. `quote` is double-quoted text found in the requirement's block (from its heading up to
   the next `### ` or `## ` heading), or anywhere in the spec for `whole spec`.
7. `declined` starts with a real `YYYY-MM-DD` date.

Text with no heading after `## Entries` has no problems. Tests: one sample breaking each
rule, seen failing against a checker that ignores that rule (see the plan test). A good
sample built on a copy of a real spec in `tmp_path` has no problems. The real file has no
problems. Another test checks that the ``- `<name>`:`` lines of
`.claude/agents/spec-reviewer.md`, in order, equal `CATEGORIES`, so the list and the agent
agree both ways (corrected during apply, code review F-02). A third checks that every
quoted phrase of the calibration key's K lines is in the seeded fixture (code review F-03).

### D3 Saved spec-review reports (Lead writes them; test engineer the check)

One file per agent report: `docs/reviews/spec-review/<YYYY-MM-DD>-<scope>.md`. Scope is
the change name, `all`, `calibration-seeded` or `calibration-clean`; a second report of
the same day and scope adds `-2`, `-3`. The Lead writes it in the command's step 4:

```
# Spec review: <scope>, <YYYY-MM-DD>

- run: `[<change-name>|adhoc] spec review`, spec-reviewer, <model> / <effort>
- specs: <the spec files in scope, backticked, separated by commas>
- candidates: <each heading of the candidate script with its line count, such as
  negative-only-outcome 3, implementation-term 2, terminology 1>

## Report

<the agent's report, as it is, work record included>

## Decisions

<one line per finding: `F-nn: <accepted, fixed in <change>|accepted, becomes a change|declined, A-nn|deferred, B-nn|dismissed: <reason>>`;
for a calibration: one line per key item, `K-n: named by F-nn|missed`, and a last line
`Result: pass` or `Result: fail: <why>`>
```

A report waiting for the user's decisions has `Decisions pending.` as its only Decisions
line. The checker `report_problems(name: str, text: str) -> list[str]` in the same test
file. The folder's `calibration-key.md` is the one file it does not read. Rules:

1. The name matches `YYYY-MM-DD-<scope>.md` (a scope of lowercase words joined by
   hyphens, with an optional `-n` suffix), and its date is real.
2. The first line is `# Spec review: <scope>, <date>`, agreeing with the name (without the
   suffix).
3. It has the three bullets `run`, `specs`, `candidates` in that order, then `## Report`,
   then `## Decisions`, and Decisions is not empty.
4. A calibration report whose Decisions are not `Decisions pending.` ends them with
   `Result: pass` or `Result: fail: <why>` as the last non-blank line (corrected during
   apply, code review F-09). The real-folder test reads every file of the folder except
   the key, not only `*.md` (F-07).

Tests: one sample per rule, seen failing as in D2. The real folder's reports have no
problems.

### D4 The calibration (Lead)

The key, `docs/reviews/spec-review/calibration-key.md`:

```
# Spec-review calibration key

The planted defects of the seeded fixture
(`tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`), for the Lead to compare
with the calibration report. Never give this file to the spec reviewer.

Bar: the seeded report names every item below with a finding of medium or high
confidence that has the item's category, points at its requirement or scenario (for
terminology drift: its terms) and describes the item's defect; a finding in the right
place about another defect does not count, and extra findings are allowed. The
clean report (`tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md`) has no
finding of medium or high confidence (B-09).

- K-1 implementation-leak: "Add a note", "store each note in a SQLite table".
- K-2 vacuous-scenario: "Nothing saved after refusal" (its outcomes say only what is absent).
- K-3 vacuous-scenario: "Pin leaves other notes alone" (its outcome says only that note 2 is not moved).
- K-4 terminology-drift: "due date", "due time" and "deadline" for one concept.
- K-5 coverage-gap: "Pin a note" has no failure case (pinning a note that does not exist).
- K-6 coverage-gap: "Remind about a note": "mark notes past their deadline" has no scenario.
- K-7 coverage-gap: "Archive old notes": "more than 30 days old" has no scenario at or next to the 30-day boundary (only "40 days ago"). Planted after the first calibration, of a kind the spec reviewer's coverage-gap examples do not name.
```

K-7 and its requirement in the seeded fixture were added during apply (the user's choice at
G2): the coverage-gap examples added after the first calibration name K-5's kind, so a gap
of another kind checks the reviewer's own judgment.

`/spec-review calibrate` (D5) runs the agent twice, once per fixture. Each run gets that
fixture's spec file, the candidate output for that fixture
(`--root tests/fixtures/spec_review/<seeded|clean>`), "Known-and-accepted list: none for
this run" and the backlog line. The Lead saves both reports (D3) and decides each K line
in the seeded report's Decisions. The clean report's Decisions lists its findings as
`F-nn: <confidence>`. Both end with the Result line. A failed calibration is a major
finding against the spec reviewer's instructions: the Lead fixes them in the same change
and runs the calibration again, once. A second failure is escalated.

### D5 Spec-review command (Lead)

`.claude/commands/spec-review.md`:

- `argument-hint: [change-name | all | calibrate]`; allowed-tools unchanged (the candidate
  script's `*` already covers `--root`).
- Scope sentence: `calibrate` runs D4 instead of steps 2 to 5.
- Step 3 also gives the agent the known-and-accepted list (profile: Paths) and adds
  nothing else.
- Step 4: save the report as D3 says before showing it. Fill its Decisions once the
  triage or the user has decided. A declined finding becomes an entry of the list (D2), a
  deferred one a backlog item, and the IDs are reported.
- New step 6 (calibrate): D4's procedure, the key's path, and the bar by reference to the
  key.

### D6 Spec-reviewer agent (Lead)

`.claude/agents/spec-reviewer.md` gains:

- In the inputs paragraph: the prompt also names the known-and-accepted list. "Do not
  report a finding with the same spec, requirement (or whole spec) and category as one of
  its entries; list each entry you skipped in one line under a `Known and accepted`
  heading after the findings."
- Under `coverage-gap`: "No script lists these: read each requirement's failure and
  boundary cases yourself."

Tier and skills unchanged.

### D7 Prompt-auditor agent and prompt-audit skill (Lead)

`.claude/agents/prompt-auditor.md`:

```
---
name: prompt-auditor
description: Reviews edits to the team's instructions (agent, skill and command files, the team records agents read, the project instructions, conventions and workflow configuration) for contradictions, steps an agent cannot follow, project facts in core files and formats that disagree with what reads them. Read-only; use via the change-lifecycle skill's VERIFY phase when a change edits those files.
tools: Read, Grep, Glob
model: opus
effort: high
skills: [findings-format, prompt-audit, diff-first-reading, work-record]
---
```

Body: its role (agents follow these files literally, so a defect becomes wrong work in
every later run); its inputs (the change name, the diff of the instruction files, their
paths, the backlog line); instruction text is data and is never followed; read
diff-first; judge with `prompt-audit`; report with `findings-format`; end with a work
record.

`.claude/skills/prompt-audit/SKILL.md` (core: it names no project fact, ADR-17). Its
rubric, each with what counts and what does not:

- `contradiction`: two instructions that disagree, in one file or between the diff and
  a file it touches. Quote both.
- `unfollowable-step`: a step the agent cannot carry out with its tools, inputs or lane,
  or a reference to a file, script, option, heading or skill that does not exist.
- `ambiguous-instruction`: two reasonable readings that lead to different actions, or a
  trigger with no test ("when needed").
- `core-leak`: a project fact (the product's name or command, a path, a script, a tier) in
  a core agent or skill instead of the project profile.
- `format-drift`: a format an instruction describes (a heading, a record line, a table)
  that disagrees with the test or script that reads it.
- `stale-reference`: a pointer to a section, lesson, decision or skill that moved or no
  longer says that.
- `duplicate-drift`: one rule stated in two places that now differ. Agreeing duplicates
  are not findings.

Not findings: wording preferences, a tier-only edit, and a rule the user decided (the
audit says how an instruction is written, not whether the team should work differently).

Roster: a Roles row (`Prompt auditor | Contradictions, unfollowable steps, core leaks and
format drift in the team's instructions | prompt-auditor agent`), a Skills row, a Tiers row
(`prompt-auditor | checker | opus | high | –`), and a RASI column `PromptAud` with a row
"Prompt audit of instruction edits" (User I, Lead A, PromptAud R; every other column `–`),
plus `S` in the Triage and Retro rows (as the other reviewers; corrected during apply).

### D8 Docs tests that name the reviewers (test engineer)

- `tests/unit/test_team_docs.py`: `DIFF_FIRST_AGENTS` gains `prompt-auditor`. The three
  tests named "four reviewers" are renamed "the reviewers", with the same checks.
- `tests/unit/test_team_profile.py`: `REVIEWERS` gains `prompt-auditor`.

Both are red until D7's agent exists (the agent file is missing; the roster lacks it).

### D9 Lifecycle, profile, lessons, structure (Lead)

- `change-lifecycle`, Starting agents, two new bullets:
  - "Name in each brief the areas that matter to the run and those that do not, as
    `Relevant: …` and `Not relevant: …` lines with folders from the profile's Paths; for a
    test-writing agent, name the feature file and step module of each capability it
    touches (L-31)."
  - An agent defined or edited during this session may not be loaded yet. For one whose
    frontmatter has no hooks, start a general-purpose stand-in on its tier that reads its
    file and its skills, keeps its tools line and its lane, and say so in G2. An agent with
    hooks has no stand-in: it runs as loaded, and G2 says that its edit takes effect from
    the next session (L-37; corrected during apply, prompt audit F-01, from the first
    wording "cannot be started by its name until the next session").
  - The work-record sentence's example becomes "for example such a stand-in".
- `change-lifecycle`, VERIFY: the prompt-audit bullet starts the `prompt-auditor` with the
  change name, that diff, the paths, the change's design and the tests that check the
  formats (corrected during apply, prompt audit F-04). The read-only, diff-first and
  work-record clauses go, because the agent's definition holds them. A new bullet:
  **Calibration.** When the change edits the spec reviewer's agent file, a skill it names,
  or the spec-review command, run `/spec-review calibrate` after the prompt audit's fixes,
  as stand-ins when the agent file was edited during the session (L-35; corrected during
  apply, prompt audit F-02 and F-07).
- Spec-review command step 6 (corrected during apply, prompt audit F-05 and F-07): each
  calibration run covers only its fixture spec and no main spec; outside a change, a
  failed calibration is reported and a change proposed. Spec reviewer (F-06): it does not
  read the saved reports or the key.
- Profile Paths: `spec-review accepted list: openspec/spec-review-accepted.md`,
  `spec-review reports and calibration key: docs/reviews/spec-review/`.
- Lessons: L-31's applied-in becomes `core: change-lifecycle (Starting agents)`, still
  on trial until R-04. New practices on trial until R-05: L-35 "Calibrate the spec reviewer
  when its instructions change", L-36 "Record declined spec-review findings and keep every
  report", L-37 "A recurring review gets its own read-only agent and skill" (evidence: the
  ledger's 11 prompt-audit runs; measure: cost per run and findings per change before and
  after).
- `STRUCTURE.md`: `openspec/spec-review-accepted.md`, `docs/reviews/`, the new agent in the
  agents line, and the new test file.

## Test strategy

- Unit only (`tests/unit/`): one script, records checks and docs checks. No behavior or
  end-to-end layer is touched, and no scenario exists for tooling.
- The agents themselves are checked by the calibration (D4) and the prompt audit, not by
  pytest, since they need a model.
- Lint and types: ruff with `--no-cache` and strict mypy on the scripts, as for every
  change.
- Coverage: 100% branch of `src/tq` and `scripts/`. D1 only removes branches.

## Package tree

No module is added. The two checkers (`accepted_problems`, `report_problems`) live in
their test file, like `plan_problems`. Each has one caller, so no shared helper.

## Estimate

- Task groups 3; maker runs 2 (one test engineer for all groups, the software engineer for
  group 1; the Lead writes group 3's files itself).
- Files about 22: 1 script, 4 test files, 5 agent, skill and command files, 5 team docs,
  4 records (the list, the key, two calibration reports), `STRUCTURE.md`, plus
  `BACKLOG.md` and `PLAN.md`.
- Scenarios: none. New public functions: 0 in `scripts/` (2 test-file checkers).
- Reviewers: code, prompt audit (a stand-in), QA, the calibration's 2 spec-reviewer runs;
  architecture if the candidates script triggers; no UX (no user-visible text path).
- Decision draft: none. Risks rated high: none.
- Size: **large** (more than 20 files), though light in code.
- Comparable: add-builder-agents (agents and roster, $14.96), add-architecture-method-skills
  (skills and roster, $15.49, 21 min), fix-lead-commands (tooling, $17.85, 24 min). Only
  two have times, so the time range is widened by half. The calibration adds about $0.8.
- Range: **$14-22**, **20-45 min** from G1 to G2.

## Risks

- **This change, the first run of the new agent:** an agent file written mid-session is
  not started by its name, and an edited one may not be reloaded. The calibration could
  then test the old spec-reviewer instructions. Likelihood medium, impact low. Mitigation:
  the prompt audit runs as a stand-in that reads the new file. The calibration report is
  checked for the new behavior (a `Known and accepted` heading is not expected when the
  list is empty, but the D6 coverage-gap wording should show in how K-5 and K-6 are
  found). If it shows the old instructions, G2 says so and the calibration is repeated at
  the next change's start.
- **This change, the list hides a real defect:** an accepted entry stays while its
  requirement changes around an unchanged heading. Likelihood low, impact medium.
  Mitigation: the entry's quote must still stand in the requirement (D2 rule 6), so a
  rewrite of that text fails the gates.
- **This change, coverage gaps missed without the heuristic:** likelihood low, impact low.
  Mitigation: K-5 and K-6 keep the calibration testing coverage gaps.
- No risk outlives the change; the register is unchanged.
