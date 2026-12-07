# Acceptance: add-skill-authoring-skill

## Outcome

The team has a skill for writing its own instruction files: `skill-authoring`. It says how
to write a skill, an agent file or a command file to the standard (frontmatter, size, a
loader, tools, tiers from the roster, no project facts in the core, the writing style) and
requires evals first for a new or rewritten one: 3 realistic prompts run with and without
it, only assertions that tell the two apart, the results in the change's `evals.md`. The
Lead loads it through `change-lifecycle`, the prompt-auditor lists it and judges against
it (with a new `authoring-standard` category), and the drafter reads it by path when it
drafts such a file. Ten passages are quoted from Anthropic's skill-creator and plugin-dev,
both Apache-2.0, with `LICENSE.txt` and a `NOTICE.md` listing each passage. CLOSE now ends
with a KPI update for you (L-68).

## Demo

The self-eval (`evals.md`), three requests run without and with the skill on sonnet:

```
                               E1 skill        E2 agent    E3 command
                               B   W  W2  W3   B    W      B    W
no project fact in core file   x   .  x   .    x    .      .    .
tier from the roster           -   -  -   -    x    .      -    -
evals plan                     x   .  .   .    x    .      x    .
rules give their reason        x   .  .   .    x    .      x    .
names its loader               x   x  .   .    x    .      -    -
names the roster rows          -   -  -   -    x    .      -    -
(. pass, x fail, - n/a; W2 and W3 are reruns after each revision)
```

Without the skill, the new agent chose haiku / low on its own (a checker below the
makers' sonnet) and the new skill used this project's own change names as examples; with
it, both follow the roster and use placeholders. Six assertions that both runs passed were
dropped (name rules, description, size, read-only tools, command fields).

## Gates

The final full gate run (after the last fix):

```
ok    uv sync                 
ok    ruff check              All checks passed!
ok    ruff format --check     943 files already formatted
ok    mypy                    Success: no issues found in 152 source files
ok    pytest --cov            5626 passed in 58.34s | TOTAL 7046 statements, 0 missed, 1806 branches, 0 partial, 100%
ok    traceability            Traceability OK
ok    openspec validate       16 passed, 0 failed
```

Earlier runs: the `verify` task passed 7 of 7 with 5625 passed; the `fixes` task passed 7 of 7.

QA: scripted pass `qa-start` 3 of 3 passed (smoke only: every changed path maps to no area); `qa-end` pack 218 of 218 passed (135.9 s), 0 open, 0 blocking. The `fixes` task's pack: 218 scenarios, 218 passed, 0 known, 0 failed, in 126 s; defect check 0 open, 0 blocking. QA run R-53: no new scenario, no defect.

Mutations (run by the Lead, both caught, files restored):
- delete "Copyright 2026 Anthropic, PBC." from `LICENSE.txt` -> `test_the_skill_authoring_folder_holds_the_license_and_the_notice` failed.
- append the literal arguments placeholder to `.claude/skills/work-record/SKILL.md` -> `test_no_skill_holds_the_literal_arguments_placeholder` failed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 5 minor | 5 | 0 | 0 | 0 |
| prompt-auditor (3 runs: the audit, its rerun, the audit of the later KPI edit) | opus / high | 14 (4 major, 10 minor) | 13 | 0 | 1 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |

No architecture review (no TRIGGER), no UX review (no user-visible text path in the diff), no spec review (no delta specs).

## Findings

Round 1:
- F-01 code-reviewer | minor | auto-fix: `NOTICE.md:15` said every other line of the folder is the team's own, but `LICENSE.txt` is not; reworded, `LICENSE.txt` named as the Apache License text.
- F-02 code-reviewer | minor | auto-fix: `NOTICE.md` lacked the list of quoted passages D2 promises; a table of the ten passages by first words and source.
- F-03 code-reviewer | minor | auto-fix: the licence test read only two lines; it asserts the copyright line and END OF TERMS AND CONDITIONS, mutation caught.
- F-04 code-reviewer | minor | auto-fix: `test_team_docs` imported a helper from a sibling test module; `SKILL_PATH` and `skills_read_by_path` moved to `tests/support/team_files.py`.
- F-05 prompt-auditor | major | auto-fix: the skill's command rule held the literal arguments placeholder, which the loader replaces when the skill loads; described in words, a records test refuses the literal in any SKILL.md, and the line arrives intact through the Skill tool.
- F-06 prompt-auditor | major | auto-fix: "rewrite" was defined so broadly that one added bullet needed evals; a rewrite replaces most of the body or structure or adds a section of rules, and is made inside a change.
- F-07 prompt-auditor | minor | auto-fix: the drafter cannot run evals; it runs none and names the loader.
- F-08 prompt-auditor | minor | auto-fix: no rubric category for misses against the standard; `authoring-standard` added to prompt-audit and named by the prompt-auditor.
- F-09 prompt-auditor | minor | auto-fix: the VERIFY brief did not give `evals.md`; change-lifecycle's prompt-audit brief gives it.
- F-10 prompt-auditor | minor | auto-fix: the skill restated when the audit runs; it points to the process skill.
- F-11 prompt-auditor | minor | auto-fix: the loader rule left out the roster row for a by-path read; added.

Round 2 (reruns; only minors fixed, no third review):
- F-12 code-reviewer | minor | auto-fix: design and tasks still described the tests before the fixes; design Test strategy (d) and (e), tasks 1.1 Reuse and the proposal marked corrected during apply.
- F-13 prompt-auditor | major | escalated (second-round major): skill-authoring's "a rewrite that comes up at a retro or a grooming becomes a planned change" contradicts team-retro step 5 (a grown skill is split by kind of work at the retro, prompt-audited only, RK-25); see Decisions for you.
- F-14 prompt-auditor | minor | auto-fix: edits between "rewrite" and "small edit" were unclear; every other edit is a small edit.
- F-15 prompt-auditor | minor | auto-fix: the drafter's loader line did not fit agents or name the report section; fixed.
- F-16 prompt-auditor | minor | auto-fix: the prompt-auditor's input list lacked `evals.md`; added to its inputs and What you read.
- F-17 prompt-auditor | minor | auto-fix: "the process skill" was undefined; names change-lifecycle.

Later edit (the user's KPI request during VERIFY, L-68), its own first audit:
- F-18 prompt-auditor | major | auto-fix: "since the last update" had no record to compare with; compared with the window before in the same table, L-68 worded the same.
- F-19 prompt-auditor | minor | auto-fix: unclear which message carries the KPI update when rituals follow; the report of the CLOSE, before the rituals.

Watchdog: ran for every unattended stretch (INTAKE to the interview, the interview's answer to G1, G1's "apply" to G2); every notice sent; no failed notice.

Overruns: none (0 of 20 runs). Work records: 20 runs, every run with a record.

Edited agents: the drafter and the prompt-auditor were edited in this session; their edits take effect from the next session (L-37); the prompt-auditor's reruns were told to read their new files by path.

User requests during the change: B-155 (subject matter expert agent, placed next, 5968f68) and B-156 (performance review of every agent and skill, tied to the KPIs, not yet placed, 019ea61 and bf67b06), each committed and pushed alone; L-68 (KPI updates now and then) recorded and written into CLOSE.

Reinstalls: none

## Maker edits to watched paths

The `report` task's watched-paths step (changed) lists 2 files changed, 50 insertions(+), 13 deletions(-); the step for new files lists none.
- `tests/records/unit/test_team_docs.py` (46 lines changed)
- `tests/records/unit/test_team_profile.py` (17 lines changed)

## Decisions for you

1. **The retro's skill split against the new rewrite rule** (F-13, prompt-auditor, second
   round, major). `skill-authoring` says a rewrite is made inside a change, and one that
   comes up at a retro or a grooming becomes a planned change; `team-retro` step 5 splits a
   grown skill by kind of work at the retro itself, with only a prompt audit (RK-25). I
   recommend keeping the retro's rule and adding one sentence to `skill-authoring`: "A
   retro's split of a grown skill by kind of work (`team-retro`, step 5) that moves text
   without changing it is a small edit: the prompt audit reads it, and it skips the
   evals." because a split that moves text unchanged alters no rule, so evals would test
   nothing, and RK-25 decided the retro's rule. "accept" applies that sentence, prompt-
   audited before the commit.
2. **The rule I added while fixing F-06** (round 1): a rewrite that comes up at a retro or
   a grooming becomes a planned change, since outside a change there is no folder for its
   evals record. I recommend keeping it because it keeps every rewrite evals-first without
   making a retro run evals; say so if you want rewrites allowed at a retro instead.

No ADR and no risk-register entry is proposed.

## Team cost

Agents of this change:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 707,137 | 1.02 | 0.51 |
| drafter | claude-sonnet-5-5 | medium | 2 | 441,221 | 0.36 | 0.18 |
| general-purpose | claude-sonnet-5-5 | medium | 10 | 2,140,058 | 1.41 | 0.14 |
| prompt-auditor | claude-opus-5-5 | high | 3 | 979,593 | 1.57 | 0.52 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 329,699 | 0.01 | 0.01 |
| test-engineer | claude-sonnet-5-5 | low | 2 | 384,189 | 0.26 | 0.13 |

Total 4.64 over 20 runs.

Lead session (`030a8102-4ba0-456b-8181-49975c77d3aa`): $7.87 (21,683,210 tokens, claude-opus-5-5, high). The first call held 45,530 tokens of context (under 50,000).

Change KPIs, as printed (targets: `docs/team/kpis.md`):

```
- Turnaround: 20 min from G1, estimate 40-80: met
- Cost per change: $12.51 (agents $4.64, Lead session $7.87), estimate $10-21: met
- Escaped defects: counted at retros, once found
- QA pack time: 74 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.6 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 63%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 20 runs: met (≤ 10%)
```

Lead's share of cost: 63%: not met: the Lead's lane held most of the build (the skill text, its licence and notice, the wiring in 6 instruction files, and 20 review fixes), and two backlog requests came mid-change.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-144 | code-reviewer | 2 | 1.02 | - | 5 (5 minor) | 0 |
| B-144 | drafter | 2 | 0.36 | - | - | 3 |
| B-144 | general-purpose | 10 | 1.41 | - | - | 0 |
| B-144 | prompt-auditor | 3 | 1.57 | - | 14 (4 major, 10 minor) | 0 |
| B-144 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-144 | test-engineer | 2 | 0.26 | 1.1 | - | 4 |

Total 4.64 over 20 runs.

Estimate against actuals:
- **Size:** medium (2 task groups plus checks, 13 files), as estimated.
- **Cost:** $12.51 (agents $4.64, Lead $7.87) against $10-21 (inside).
- **Time:** 20 min from G1 (13:46Z) to the report, against 40-80 (below the range).

## Tier changes

None.

Reply "accept", or say what to change.

## At G2's answer

The user accepted. Decision 1 applied: the sentence on a retro's split was added to
`skill-authoring`; its prompt audit (prompt-auditor, opus / high) found 1 minor
(F-20, ambiguous-instruction: `team-retro` step 5 did not limit a split to moving text
unchanged), auto-fixed in `team-retro` step 5. Decision 2 kept as recommended.
