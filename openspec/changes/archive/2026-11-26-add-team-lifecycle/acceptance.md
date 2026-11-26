# Acceptance: add-team-lifecycle

## Outcome

- Changes now run between two gates. You approve a brief (G1, in chat) and accept a report
  like this one (G2). After you answer "accept", the Lead commits, archives and commits
  without asking again. In-scope findings are fixed without asking; the rest reach you here.
- `/deliver <change>` runs build, verify and this report in one go, following the
  `change-lifecycle` skill.
- A read-only `code-reviewer` agent reviews every change's diff and proposes mutations
  that prove a test can fail.
- Every agent has a pinned model and effort, kept equal to `docs/team/roster.md` by a test.
- Costs come from actual usage. `scripts/agent_costs.py harvest` prices every run from the
  transcripts Claude Code already keeps, and `report` sums them by agent, change, date or
  session. The figures are API list-price equivalents.
- A retro after every 4th lifecycle change moves tiers by fixed rules.

## Demo

```
$ uv run python scripts/agent_costs.py report --change add-team-lifecycle
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 1 | 454,213 | 0.86 | 0.86 |
| general-purpose | claude-opus-5-5 | high | 1 | 1,223,547 | 1.38 | 1.38 |
| solution-architect | claude-fable-5-2 | xhigh | 1 | 775,609 | 4.16 | 4.16 |
Total 6.41 over 3 runs
```

One ledger row was checked by hand against its transcript: QA run `a60dfe5c…`, 0.161380 USD
both ways.

## Gates

- `uv run ruff check --no-cache` and `ruff format --check --no-cache`: clean (230 files).
- `uv run mypy`: no issues in 26 source files.
- `uv run pytest --cov`: 1317 passed, 0 failed. Branch coverage 100.00% (floor 90%).
- `scripts/check_traceability.py`: OK. `openspec validate --all --strict`: 7 passed.
- Architecture structural trigger: none. No `/architect review` was needed.
- QA, scripted pass (no user-visible change): change scope 3 of 3 passed. Full pack: 47
  scenarios, 38 passed, 9 known, 0 failed. Defects: 8 open, 0 blocking.
- Mutation checks: 14 mutations across three rounds, every one caught by a named test,
  4 of them from the reviewers.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code review, round 1 (general-purpose stand-in; the agent was not registered yet) | opus / high | 13 + 2 seen in passing | 14 | 1 (B-26) | 0 | 0 |
| code-reviewer, round 2 (the real agent) | opus / high | 7 + 2 seen in passing | 9 | 0 | 0 | 0 |
| solution-architect, `decide` ADR-15 | fable / xhigh | 1 draft + 9 choices + 2 fitness tests | 11 | 0 | 1 | 0 |

Round 2 is the last review round. Its fixes were not reviewed again; they are covered by
the new tests and mutations.

## Findings

Round 1 (code review):

- F-01 test-weakness, major: the Haiku long-prompt tier was untested with cached tokens.
  Tests added; the mutation `prompt` → `input` is now caught.
- F-02 error-path, major: a failed write could truncate the ledger. It is now written to a
  temporary file and swapped in, and a malformed ledger is refused.
- F-03 test-weakness, major: `report --since` was untested from the command line. Test
  added; the mutation is caught.
- F-04 skipped-line kinds untested: fixed. F-05 `--since` format unchecked: fixed. F-07
  unpriced rows showed `0.00`: they now show `-`. F-08 missing prices or a vanished
  transcript gave a traceback: they now give exit 3, or skip and count.
- F-09 dates: a run is now dated by its last response, as a UTC day. The Lead found the same
  flaw independently when `--since` missed a long session.
- F-10, F-11, F-12 readability and simplification: applied.
- F-06 `/deliver` tool list: narrowed to named scripts and `openspec instructions`,
  `validate` and `status`. Bytecode cleanup and `git ls-files` were added. Edit and Write
  stay, because BUILD writes code; the task text was corrected.
- F-13 frontmatter key list: the task text was corrected to the full documented set.
- Seen in passing: `CLAUDE.md` had dropped "commit only when asked" for work outside a
  change. Restored, and `CLAUDE.md` is still 61 lines.
- Seen in passing: `scripts/` is outside the coverage gate. Moved to backlog as B-26.

Round 2 (code-reviewer):

- F-01 major: the retro would have fired at once over 13 old changes. `docs/team/.retro` is
  now seeded with them, and a test checks it.
- F-02 major: the diff recipe dropped new files' content. It now gives the exact
  `git ls-files` recipe.
- F-03 and F-04 major: a damaged ledger or price table still gave tracebacks, and exit 3 was
  untested. Fixed: header check, number check, `csv.Error`, plain messages. Tests prove the
  ledger is not rewritten.
- F-05 major: no command gave the Lead's session total. `report --run <id>` added.
- F-06 week dates passed: a strict regex was added, with 4 bad forms tested.
- F-07 close order: now numbered steps, the same in the skill and the archive guidance.

Architect (ADR-15 draft): all nine choices were written into the record, the roster and the
skill:

- ADR-12 and ADR-13 practice change. The four commands and `.claude/rules/adr.md` were
  reworded, and a test checks every agent-starting command names the lifecycle.
- A retro window with no evidence moves nothing, with thresholds of 2 changes and 1
  accepted finding.
- "Mechanical" means severity minor.
- One step is one effort level.
- A checker below the Lead's tier is escalated.
- Decision records are named at both gates.
- Deferring a crash defect, or dismissing a blocker or major finding, always escalates.
- "Accept" counts only as the answer to a report that was shown.
- A tier-only edit needs no prompt audit.

Both fitness tests were added: `acceptance.md` for every lifecycle change, and ADR mentions
in `docs/team`. Not done: adding cost or attention drivers to `drivers.md` (the architect's
confidence was low).

## Decisions for you

1. **ADR-15 (proposed)**, "A Lead runs each change between two user gates, and agent tiers
   move by rule within guardrails". It also records the architect's nine choices above,
   which went beyond the proposal. Among them: the retro thresholds (2 changes, 1 accepted
   finding), "mechanical = minor", and two new always-escalate cases. I recommend
   accepting: each choice closes a gap the reviews found. "accept" accepts it; name any
   choice to strike.
2. **QA on sonnet / high.** You approved this at G1. The architect now leans toward holding
   QA at opus, because the measured saving is about 0.08 USD per run and QA is the last
   checker, so you would be the one to find its misses. I recommend keeping the trial: the
   revert rule undoes it on the first escaped defect. Say "QA back to opus" to change it.

Changes made at your request during apply, already applied:

- `solution-architect` `decide` now runs at the default with a reading list. Fable is only
  for `audit`.
- `spec-reviewer` and `solution-architect` default effort is now medium.
- `code-reviewer` and `stack-evaluator` stay at high: the evidence is in the roster.

## Team cost

API list-price equivalent, USD:

- Agents for this change: **6.41**
  - architect `decide` on Fable / xhigh: 4.16
  - code review round 1 (stand-in): 1.38
  - code review round 2: 0.86
- Lead, this session (`report --run d59c384f…`): opus / high 9.76, the work since you
  switched to Opus, which is this change's proposal and apply. The same session also has
  53.25 on sonnet / medium from earlier changes.
- About **16.2** for this change. The Lead is 60% of it.

The `decide` run cost 65% of the agent spend. That is why the roster no longer raises
`decide`.

## Tier changes

- solution-architect: `decide` is no longer raised to Fable; default effort high → medium.
  Your request, 2026-11-26.
- spec-reviewer: default effort high → medium. Your request, 2026-11-26.
- qa-engineer: opus → sonnet / high, a trial approved at G1.

Backlog added: B-26 (scripts under the coverage gate), B-27 (Stage 2: project profile and
skills), B-28 (Stage 3: builders and UX reviewer).

Reply "accept", or say what to change.
