# Acceptance: lessons-into-skills

## Outcome

Every lesson the team follows as procedure now lives in a core skill that loads when its
work starts, so each agent doing that work gets it, and it travels with the team core.
14 of the 23 lessons that lived outside skills moved:

- `tdd-red-green`: L-10, L-11, L-12.
- `review-checklist`: L-11.
- `findings-format`: L-23.
- `spec-writing`: L-36.
- `architecture-evaluation`: L-27.
- `exploratory-testing`: L-52.
- `change-lifecycle`: the Lead's side of L-08, L-12, L-13, L-25, L-46, L-48 and L-57.
- the new `team-retro` skill: L-07.

The old places point to the skills.

The other 9 stay where they are, each with a reason the record's test checks:

- `authority` (5): your tier and authorization decisions, kept in the roster.
- `enforced` (2): rules a guard or a test refuses to break.
- `always-on` (2): the real-data rule, which must hold on every call.

The retro procedure and its tier rules are now one skill (`team-retro`), read only at a
retro, so the Lead no longer carries them in every session. `CLAUDE.md` "Lessons learned"
is one pointer line. A lesson written into a skill after VERIFY (at your G2 answer, at
CLOSE, at a grooming or a retro) is checked by the prompt auditor before it is committed
(ADR-30 rule 4, your G1 answer). B-121 (the reusable team as a quality driver, your G1
answer) waits with separate-team-core.

## Demo

The lessons record's check on the real record, then on two broken copies (Python calling
`lessons_problems` from `tests/unit/test_team_docs.py`; no product run):

```
real record: no problems
L-03 without its reason: ['L-03: an applied lesson needs a core skill in applied in, or outside skills']
L-41 with a skill and a reason: ['L-41: outside skills is given, but a core skill applies the lesson']
```

## Gates

After the last fix, `uv run python scripts/run_gates.py`:

```
ok    uv sync                 0.0s  Checked 24 packages in 0.28ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  720 files already formatted
ok    mypy                    0.3s  Success: no issues found in 120 source files
ok    pytest --cov           34.1s  4204 passed in 33.17s | TOTAL 5022 0 1198 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.8s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

QA:

- The scripted pass at `qa-start`: 3 scenarios, 3 passed (smoke only; no changed file maps
  to a product area).
- The pack at `qa-end`: 205 scenarios, 205 passed, 0 known, 0 failed, 0 fixed? in 179 s.
- After the first round of fixes (`fixes`): 205 of 205 passed in 191 s.
- Defect check: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 4 | 3 | 1 (B-121, the user at G1) | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 10 | 10 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 9 | 9 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |
| test-engineer (3 runs, maker) | sonnet / low | 0 | – | – | – | – |

No architecture review: the candidates script printed no TRIGGER. No UX review: no
user-visible text path changed. No calibration: the spec reviewer's agent file changed
(its declined-findings sentence now points to `spec-writing`), but the change moves the
rule's text without changing what it tells the agent. A spec-review calibration is due
if you count that as a change to what it is told; I judged it is not.

## Findings

Architect (decide, at PROPOSE):

- F-01 undocumented-decision | major: a lesson written into a skill at CLOSE or a retro
  skips VERIFY's prompt audit, which ADR-17 requires. Adopted as ADR-30 rule 4; you
  approved it at G1.
- F-02 cohesion-coupling | minor: L-36, L-08, L-11 and L-12 were placed in skills their
  acting role does not load. Fixed in the design at PROPOSE.
- F-03 rule-violation | minor: L-25 was called `enforced`, but nothing enforces it. Fixed:
  its rule went into `change-lifecycle` PROPOSE step 3.
- F-04 fitness-gap | minor: no quality driver states the reuse intent. Backlog: B-121, by
  your G1 answer.

Code reviewer, round 1:

- F-01 test-weakness | major: no sample checked the main rule for an `applied` entry.
  Fixed: the mutation survived before the fix and fails a new sample after it.
- F-02 test-weakness | minor: no sample put `outside skills` in the wrong place. Fixed, and
  proven by its mutation.
- F-03 test-weakness | minor: no sample had an empty reason. Fixed, and proven by its
  mutation.
- F-04 correctness | minor: rule 6 accepted a directory or an absolute path. Fixed: the
  check now uses `is_file()` and refuses absolute paths. A directory sample proves it.
- F-05 contract-drift | minor: ADR-30's pattern was `\S.+` while the check uses `\S.*`.
  Fixed in the ADR.
- F-06 readability | minor: the outside-skills helper was hard to follow. Restructured.
- Seen in passing: the plan row said 13 and 10. Fixed to 14 and 9.

Code reviewer, round 2 (minor only, fixed with no third review):

- F-01 test-weakness: no test covered the absolute-path guard. A new test fails without
  the guard (mutation run).
- F-02 contract-drift: ADR-30 and design D4 said "path" where the check now needs a
  file. Fixed.
- F-03 readability: the field-order condition was split across lines. A constant now
  holds the two orders.
- F-04 readability: a local `why` held an error message. Fixed.

Prompt auditor, round 1:

- F-01 unfollowable-step | major: a correction written at your G2 answer or at a grooming
  would edit a skill with no audit. Fixed: Starting a change now names when to audit, and
  CLOSE step 4 points to it.
- F-02 ambiguous-instruction | minor: the retro had no commit step, and CLOSE step 6
  omitted the edited skill. Fixed.
- F-03 ambiguous-instruction | minor: `team-retro` step 5 did not record the counts or
  audit a split, and it cited ADR-30 for a rule that comes from RK-25. Fixed.
- F-04 duplicate-drift | minor: two places dropped the `outside skills` alternative.
  Fixed.
- F-05 format-drift | minor: the format note left out what makes an `enforced` file
  valid. Fixed.
- F-06 stale-reference | minor: the roster's "retro rules' medium floor" pointed to
  moved text. Fixed. Line 120's "by the retro rules" stays, because the Retro rules
  heading points to `team-retro`.
- F-07 ambiguous-instruction | minor: "a gate" in the commit rule also covered G1. Fixed:
  G1's "apply" commits nothing.
- Seen in passing: "on the same line" in the L-11 bullets made the lesson stricter than
  before (two existing suppressions have their reason on the line above). Removed.

Prompt auditor, round 2 (minor only, fixed):

- F-01: the retro's commit now waits for the audit fixes of steps 4 and 5.
- F-02 (older than this change): the roster said "the QA engineer's sonnet tier", but
  that tier is haiku. The line now says "tier".

QA: no findings and no defects.

Process (the Lead, minor):

- RK-25 was appended to the register with a shell heredoc rather than the file tools
  (L-20). No prompt resulted.
- At PROPOSE I made one stray artifacts lookup with a placeholder slug. It was refused
  and not retried; nothing was read or published.

Watchdog and notices: the watchdog ran for every unattended stretch: from "start next"
to the interview notice, from the interview answers to the G1 notice, and from "apply" to
this report. No notice failed (interview and G1 were sent; G2 is sent with this report).

Overruns: none. Every run reported inside its time box (the longest was the architect, at
about 4.5 of its 20 minutes).

Agent files: four agent files were edited during this session (code-reviewer,
solution-architect, spec-reviewer, qa-engineer). The edits take effect from the next
session (L-37); this session's reviewers ran the old text.

## Maker edits to watched paths

- `tests/unit/test_team_docs.py`: 204 insertions, 14 deletions (test engineer, three runs).
  The lessons record's checker gained the `outside skills` field and the seven rules of
  D4, with a sample for each rule. Every existing rule and message is unchanged except
  rule 1, whose message now names the optional field. The good sample now names a core
  skill.

No new files in the watched paths.

## Decisions for you

- **ADR-30** (proposed): "An applied lesson's rule lives in a core skill, unless the
  user's authority, a check or an always-on safety rule holds it". "accept" accepts it,
  together with ADR-20's amendment line.
- **RK-25** (proposed register entry, medium likelihood, low impact): lessons written into
  widely loaded skills grow every agent's context. Mitigation: ADR-30 rule 1's narrowest
  skill, and the retro lists each skill's line count beside the last retro's (`team-retro`
  step 5). "accept" keeps it in the register.

## Team cost

Agents, change lessons-into-skills (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 647,921 | 1.06 | 0.53 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,621,504 | 1.55 | 0.78 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 265,113 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 1,186,385 | 1.29 | 1.29 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 1,470,411 | 0.67 | 0.22 |

Total 4.59 over 9 runs.

Lead session (5501cce1-0d45-484c-9b4d-791d6a1b553d): 9.28 USD, 24,871,440 tokens. First
call: 45,861 tokens of context, under 50,000.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-107 | code-reviewer | 2 | 1.06 | - | 10 (1 major, 9 minor) | 0 |
| B-107 | prompt-auditor | 2 | 1.55 | - | 9 (1 major, 8 minor) | 0 |
| B-107 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-107 | solution-architect | 1 | 1.29 | - | 4 (1 major, 3 minor) | 0 |
| B-107 | test-engineer | 3 | 0.67 | 1, 1.1 | - | 3 |

Every run has a work record.

Estimate against actuals:

- Size: estimated large; it was 2 groups, about 25 files and 9 agent runs. Large is right
  by files and reviews.
- Cost: $13.87 in total (agents $4.59, Lead $9.28) against $22-42. Below the range: the
  build was one test file and the Lead's text, and the reruns were small diffs.
- Time: about 20 minutes from G1 ("apply", 18:04 UTC) to this report (about 18:24 UTC),
  against 60-120. Below the range: the makers' runs were short (27 to 89 s), and the
  reviewers ran in parallel with QA.

## Tier changes

None.

Reply "accept", or say what to change.
