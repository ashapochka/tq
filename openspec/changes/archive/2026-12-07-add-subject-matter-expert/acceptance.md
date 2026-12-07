# Acceptance: add-subject-matter-expert

## Outcome

The team has a subject matter expert. It is a read-only agent on opus / medium that may search
the web safely. It knows how other task trackers handle scheduling, task management and
reminders, and what the market offers. The team consults it on every product change (a
feature or a defect fix):
- before your PROPOSE interview;
- beside the spec review of the delta specs;
- on the demo before G2 (the fast lane included);
- when a grooming places product items.

You can also ask it yourself with `/consult <question>`.

Its knowledge comes from four sourced, dated domain skills in `.claude/domain-skills/`. These
are tq's own files, not the team core (ADR-40, proposed): a copy of the core leaves them
behind, and four new fitness checks (FT-6 to FT-9) keep them apart. It reports in the team's
findings format. A new feature it suggests becomes a backlog item with a trigger, never a
fix inside the change. Wording stays with the UX reviewer and spec quality with the spec
reviewer.

## Demo

The product does not change. The demo is the expert at work in the evals (`evals.md`), as a
stand-in that read the agent file. Shown here: its spec review of a made-up delta,
`add-snooze`, in which snooze moves the due time 10 minutes ahead. Excerpt:

```
### F-01 surprise | major | confidence medium
- evidence: "move the task's due time to 10 minutes after the time the command runs"
- why: in the products I know, snooze postpones the alert, not the task's deadline.
  Todoist keeps the reminder apart from the due date [1] ... A user who snoozes a bill
  reminder loses the fact that it was due at 17:00.
### F-02 missing-case | major | confidence high
- why: run on a task due next Friday, snooze pulls the due time earlier ...
### F-05 idea | minor | confidence medium
- proposal: backlog item "snooze length option", trigger: the user asks for a length
  other than 10 minutes.
Seen in passing (for the spec reviewer): scenario 3 uses the placeholder <now + 10 minutes>.
```

The baseline without the agent file answered from memory, without sources and outside the
findings format. In demo mode it also claimed tq had no way to change a due time; tq does
(`tq <id> --due`).

## Gates

The last full gate run (7 of 7 gates passed):

```
ok    uv sync
ok    ruff check              All checks passed!
ok    ruff format --check     956 files already formatted
ok    mypy                    Success: no issues found in 152 source files
ok    pytest --cov            5648 passed | TOTAL 7046 statements, 0 missed, 1806 branches, 0 partial, 100%
ok    traceability            Traceability OK
ok    openspec validate       16 passed, 0 failed
```

QA: run R-54; scripted pass `qa-start` 3 of 3 passed (smoke); `qa-end` pack 218 of 218 passed; the `fixes` task's pack again 218 of 218 passed; defect check 0 open, 0 blocking.

Mutations (run by the Lead; files restored):
- code review F-02 (`return path` in `_slashed`): survived before the fix, caught after.
- code review F-03 (delete the step-5 spec start): survived before the fix, caught after.
- code review F-06 (drafter in all four starts): caught after the fix.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 2 (2 minor) | 2 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 6 (1 major, 5 minor) | 6 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 12 (4 major, 8 minor) | 12 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |

The solution architect also drafted ADR-40 (proposed) and proposed RK-44, which the Lead wrote to the register at PROPOSE with RK-42 and RK-43. No architecture review (no TRIGGER), no UX review (no user-visible text path changed).

## Findings

IDs are numbered per agent and round, as the reviewers printed them.

Solution architect (decide, at PROPOSE):
- SA F-01 solution-architect | fitness-gap | minor | auto-fix: FT-9 named no names; folded into the design as a test.
- SA F-02 solution-architect | stale-decision | minor | auto-fix: the loader bullet in `skill-authoring` was stale; edited.

Code review, round 1 (fixed by the test engineer):
- CR1 F-01 code-reviewer | correctness | major | auto-fix: FT-6 was blind to hyphenated frontmatter keys such as `allowed-tools`; fixed.
- CR1 F-02 code-reviewer | test-weakness | minor | auto-fix: the `_slashed` boundary was untested (mutation survived); test added, mutation caught.
- CR1 F-03 code-reviewer | test-weakness | minor | auto-fix: the lifecycle test did not tie each start point (mutation survived); tied, mutation caught.
- CR1 F-04 code-reviewer | simplification | minor | auto-fix: a redundant assertion removed.
- CR1 F-05 code-reviewer | readability | minor | auto-fix: module docstring added.

Code review, round 2:
- CR2 F-06 code-reviewer | test-weakness | minor | auto-fix: the rewritten lifecycle test no longer named the agent (mutation "drafter in all four places" survived); fixed, mutation caught.

Prompt audit, round 1 (fixed by the Lead in the instruction files):
- PA1 F-01 prompt-auditor | contradiction | major | auto-fix: the market skill said a CLI cannot do reminders, against the notifications skill; made consistent.
- PA1 F-02 prompt-auditor | ambiguous-instruction | major | auto-fix: three definitions of "product change" (refactorings caught); one definition kept.
- PA1 F-03 prompt-auditor | ambiguous-instruction | major | auto-fix: consult applied only inside the interview step; scope widened and stated.
- PA1 F-04 prompt-auditor | ambiguous-instruction | major | auto-fix: the demo transcript could go stale after fixes; rule to record it again added.
- PA1 F-05 prompt-auditor | duplication | minor | auto-fix: the web-check rule was duplicated in skills; kept in one place.
- PA1 F-06 prompt-auditor | unsourced-claim | minor | auto-fix: unsourced claims were stated as fact; sourced or softened.
- PA1 F-07 prompt-auditor | ambiguous-instruction | minor | auto-fix: the demo input was undefined; defined.
- PA1 F-08 prompt-auditor | ambiguous-instruction | minor | auto-fix: the consult format for a list of items was missing; added.
- PA1 F-09 prompt-auditor | ambiguous-instruction | minor | auto-fix: idea severity was undefined; defined.
- PA1 F-10 prompt-auditor | map-entry | minor | auto-fix: the map entry listed topics; reduced.

Prompt audit, round 2 (only minors fixed, no third review):
- PA2 F-01 prompt-auditor | ambiguous-instruction | minor | auto-fix: the fast lane sat inside the PROPOSE definition; moved out.
- PA2 F-02 prompt-auditor | contradiction | minor | auto-fix: "fewer products per item" against the three-product rule; reconciled.

Process findings (minor, the Lead's):
- 4 runs without a work record: the four eval with-runs (E1, E2, E3 and the E3 rerun), all general-purpose, no item. The Lead's brief told them to put the work record in the report file and return only the path, so harvest found none.
- The Lead graded the evals itself instead of running the planned sonnet grader (recorded in `evals.md`).

Watchdog: ran for every unattended stretch (started at "start next", restarted after the interview and after G1's apply); no notice failed.

Overruns: none (0 of 26 runs).

Note: the new agent became available in this session during BUILD, but every run in this change used general-purpose stand-ins on sonnet / medium for the evals; the agent's own tier (opus / medium) has not run yet.

Reinstalls: none

## Maker edits to watched paths

The `report` task's watched-paths step (changed) lists 6 files changed, 272 insertions(+), 1 deletion(-); the step for new files lists none.
- `scripts/team/team_lib/time_analysis.py` (1 line changed)
- `tests/records/unit/test_team_docs.py` (21 lines changed)
- `tests/records/unit/test_team_profile.py` (20 lines changed)
- `tests/shared/unit/test_structure_map_shared.py` (40 lines changed)
- `tests/support/map_key_checks.py` (95 lines changed)
- `tests/tooling/unit/team/test_structure_keys.py` (96 lines changed)

## Decisions for you

- **ADR-40 (proposed): a project's domain skills are adapter, in `.claude/domain-skills/`,
  found through the map's `domain skills` key.** I recommend accepting it. The alternative,
  `.claude/skills/`, would need exceptions carved into four core checks. At G1 you left the
  folder at my recommendation. "accept" accepts it.
- **The register.** RK-42 (expert runs raise each product change's cost), RK-43 (market
  facts go stale) and RK-44 (an unreviewed domain-skill edit becomes instructions) were
  written at PROPOSE, as the G1 brief said. No review proposed another entry or a change to
  one.
- **The expert's first real run is the next product change.** Every run here was a sonnet
  stand-in, so the opus / medium agent has not run yet. I recommend no action: the KPIs and
  RK-42 watch its cost at the next retro.

## Team cost

Agents of this change:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,762,866 | 1.43 | 0.71 |
| devops-engineer | claude-sonnet-5-5 | medium | 1 | 120,927 | 0.07 | 0.07 |
| drafter | claude-sonnet-5-5 | medium | 1 | 129,062 | 0.21 | 0.21 |
| general-purpose | claude-sonnet-5-5 | medium | 15 | 5,669,815 | 3.72 | 0.25 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,090,238 | 1.53 | 0.77 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 398,570 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 803,202 | 0.89 | 0.89 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 1,093,525 | 0.62 | 0.21 |

Total 8.48 over 26 runs.

Lead session (`d3d7617c-d033-451d-8f59-1d02ca0a4749`): $10.56 (30,836,630 tokens, claude-opus-5-5, high). The first call held 45,471 tokens of context (under 50,000).

Change KPIs, as printed (targets: `docs/team/kpis.md`):

```
- Turnaround: 24 min from G1, estimate 100-200: met
- Cost per change: $19.04 (agents $8.48, Lead session $10.56), estimate $25-50: met
- Escaped defects: counted at retros, once found
- QA pack time: 101 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.6 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 55%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 26 runs: met (≤ 10%)
```

Lead's share of cost: 55%: not met: the Lead writes every file no maker may write (the agent, the command, four domain skills from four research notes, the lifecycle, roster and map wiring, ADR-40, the register), and read six eval outputs and two review rounds of instruction findings.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-155 | code-reviewer | 2 | 1.43 | - | 6 (1 major, 5 minor) | 0 |
| B-155 | devops-engineer | 1 | 0.07 | 2.1 | - | 1 |
| B-155 | drafter | 1 | 0.21 | - | - | 5 |
| B-155 | general-purpose | 11 | 2.49 | 3.1, 3.2, 3.3 | - | 0 |
| B-155 | prompt-auditor | 2 | 1.53 | - | 12 (4 major, 8 minor) | 0 |
| B-155 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-155 | solution-architect | 1 | 0.89 | - | 2 (2 minor) | 0 |
| B-155 | test-engineer | 3 | 0.62 | 1.1 | - | 11 |
| no item | general-purpose | 4 | 1.23 | - | - | 0 |

Total 8.48 over 26 runs; 4 runs without a record (named under Findings).

Estimate against actuals:
- **Size:** large, as estimated.
- **Cost:** $19.04 (agents $8.48, Lead $10.56) against $25-50 (below the range).
- **Time:** 24 min from G1 to the report, against 100-200 min (below the range).

## Tier changes

None. The new agent's tier (checker, opus / medium, no raise) is the one you chose at the
PROPOSE interview, inside the guardrails.

Reply "accept", or say what to change.
