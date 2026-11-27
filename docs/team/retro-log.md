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
