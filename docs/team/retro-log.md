# Team retro log

One entry per retro, newest last. Heading format:
`## R-nn YYYY-MM-DD | changes: <names> | rows: <ledger rows read>`.
Each entry has a table per agent (runs, cost, accepted, dismissed, escaped),
the tier changes made with the rule that allowed them, and anything escalated.

## R-01 2026-11-27 | changes: add-team-lifecycle, fix-database-errors, add-team-profile, gate-script-coverage | rows: 24

The first retro: the four changes archived under the lifecycle. The ledger has 24 rows from
2026-11-26 on. Of those, 4 ad-hoc runs and 1 run for the next change (add-builder-agents)
are outside the window. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer | 5 (1 on fable) | 7.41 | 1.48 (fable 3.62, opus 0.95) | 44 | 4 | 0 | yes (gate-script-coverage F-01, F-02, F-09) |
| solution-architect | 5 (1 on fable) | 6.13 | 1.23 (fable 4.16, opus 0.49) | 27 | 0 | 0 | yes (gate-script-coverage F-01) |
| qa-engineer | 3 | 1.89 | 0.63 | 7 (1 defect, D-10) | 5 | 0 | yes (D-10 is `wrong`, mapped to major) |
| spec-reviewer | 1 | 0.29 | 0.29 | 7 | 0 | 0 | – (1 change only) |
| general-purpose (stand-ins: review, prompt audit, test writer) | 3 | 3.99 | 1.33 | – | – | – | – |
| stack-evaluator | 0 | – | – | – | – | – | – |
| Lead (one session, sonnet then opus) | 1 | 99.50 | – | – | – | – | – |

The total is about 119.21. **The Lead is 83%.**

**Tier changes: none.**
- **Down one step:** no agent qualifies. Each agent that ran in two or more changes had an
  accepted finding rated major.
- **Up one step:** no escapes.
- **The QA trial on sonnet / high** (since 2026-11-26) ran three changes with no escape. It
  is **confirmed** and is no longer a trial.
- **The code reviewer is not eligible for a medium trial.** It found three accepted majors
  in gate-script-coverage, two of them confirmed by surviving mutations.

**Observations.**
- **Fable runs cost 4 to 8 times opus per run for these agents.** The decisions already
  made (no fable for `decide` or code review) hold.
- **The Lead dominates.** Its context is one session spanning four changes, with about
  150 M opus tokens, mostly cache reads. Two levers follow:
  - Stage 3 (add-builder-agents) moves building to sonnet makers.
  - A fresh session per change keeps the Lead's context small. That is recommended to the
    user, since it is their habit to set, not a tier.
- **The sonnet test writer** (a general-purpose stand-in) made 21 sound tests for 0.60.
  That is the first evidence for sonnet makers.

**Escalated: none.**

## R-02 2026-11-27 | changes: add-builder-agents, add-repository-map, add-work-records, split-cli-service-store | rows: 47

The four changes since R-01. The ledger rows are 43 agent runs (8, 7, 16 and 12) and 4 Lead
rows. The Lead's share of the long session d59c384f is its total less the 99.50 counted at
R-01, so it is approximate and includes R-01 itself. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer | 8 (2 per change) | 6.84 | 0.86 | 41 (11 major) | 2 | 0 | yes (all three changes before split-cli-service-store) |
| prompt audit (general-purpose, opus / high) | 2 | 4.27 | 2.13 | 25 (5 high, 4 major) | 0 | 0 | yes |
| test-engineer | 14 | 3.09 | 0.22 | 10 spec-doubts | 0 | – | – |
| software-engineer | 9 | 2.31 | 0.26 | 4 | 0 | – | – |
| solution-architect | 3 | 1.79 | 0.60 | 6 (decide, unrated) + 6 minor | 1 note | 0 | unrated in add-builder-agents |
| qa-engineer | 4 | 1.02 | 0.26 | 2 observations (0 defects) | 3 | 0 | no |
| ux-reviewer | 2 | 0.63 | 0.31 | 5 minor | 0 | 0 | no |
| general-purpose (sonnet test-writer stand-in) | 1 | 0.31 | 0.31 | – | – | – | – |
| spec-reviewer | 0 | – | – | – | – | – | – |
| Lead (tail of d59c384f, then one fresh session per change) | 3 sessions | about 35.75 (15.75, 10.58, 9.42) | about 10 per change in a fresh session | – | – | – | – |

The total is about 56.0. **The Lead is about 64%** (83% at R-01). Agents are 20.26: the
code reviewer 34% of that, the prompt audit 21%, the makers 27%, the architect 9%.

**Tier changes.**
- **qa-engineer: down one step on trial, sonnet / high to sonnet / medium, for 2 changes.**
  It ran in all four changes; its accepted findings (two observations) were minor and
  nothing escaped it. Within the guardrails: a checker on sonnet equals the makers.
- **ux-reviewer qualifies for a trial but is escalated, not moved.** It ran in 2 changes
  with 5 accepted minor findings and no escape. One step from opus / medium is sonnet /
  high, which goes against the user's rule that reviewers stay on the stronger models, and
  it would save about 0.15 per change.
- **No move for the others.** The code reviewer and the prompt audit had accepted majors.
  The architect's `decide` findings were unrated. The spec reviewer did not run.
- **Makers: no move.** A code-review finding during BUILD is the designed check on a
  maker, not an escape; an escape for a maker is a defect found after G2 by QA or the
  user. None was. This reading is put to the user to confirm.

**Observations.**
- **A fresh session per change worked.** The Lead fell from 83% to 64% and to about 10 per
  change. In a fresh session about 57% of the Lead's cost is cache reads, 24% cache writes
  and 19% output, over about 116 calls.
- **The Lead's fixed context is about 106,000 tokens before any work.** That is the first
  call of both fresh sessions, against about 11,000 for a subagent. Most of it is
  user-level plugin, MCP and skill listings unrelated to `tq`, read again on every call.
  The median call reads about 230,000 tokens, because the PROPOSE reading stays in context
  for the rest of the change.
- **Wall-clock time is about half the Lead's own serial work.** In split-cli-service-store,
  G1 to G2 took 27 minutes. Agents were active about 13 minutes, each run 0.3 to 2.5
  minutes, and the reviews ran in parallel. The Lead worked alone for about 10 minutes
  between BUILD and VERIFY (gates, fingerprint, mutations, the structural check).
- **The code reviewer's fixes pass costs as much as its first pass** (0.92 and 0.92 in
  split-cli-service-store, 0.95 each in add-work-records), although it reviews a much
  smaller diff. The pass still has value: it found 2 new majors in add-builder-agents.
- **The prompt audit is the costliest single run** (2.62 and 1.65). It runs on opus / high
  as a general-purpose stand-in with no tier in the roster.
- **Makers bounced on design gaps**: 9 spec-doubts in add-work-records. Three of the four
  test-engineer groups went back once.
- **One finding was reported twice:** the stale storage rule, by the code reviewer and the
  architect.

**Backlog triggers at this retro:** B-39 and B-41 fire. B-37 and B-38 are put to the user
with a recommendation. B-14's trigger has also passed: 27 open items.

**Escalated:** the ux-reviewer trial, and the reading of "escape" for makers.

**The user's answers (2026-11-27):** all recommendations accepted. The ux-reviewer stays on
opus / medium. A maker's escape is a defect in its lane found after G2 (by QA or the user); a
finding during BUILD or VERIFY is the designed check. B-37: visible in G2, not protected.
B-38: fingerprint the `.venv` start-up files. Order: B-29 with B-41, then a lifecycle
change for B-39 with B-37, B-38 and B-43, then the whole-spec review, then B-21, B-19 and
B-31. B-44 (trim the Lead's fixed context) was added and is taken on now.
