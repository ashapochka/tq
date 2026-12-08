# Acceptance: tune-team-skills

## Outcome
Three team skills carry the research's ranks 5 to 7:
- `tdd-red-green` (B-150): a test goes through the code's public interface and patches only
  what lies outside the unit (the clock, the environment, a subprocess, the network, a file
  location), never a function that computes the result.
- `team-retro` (B-151): the grooming's plan brief asks the user, as one of its Questions, to
  run `/skill-doctor` and paste its report; the retro log keeps each skill's context cost and
  the skills not invoked, and a skill that two recorded reports show as not invoked, with no
  loader `skill-authoring` accepts, is proposed for deletion or merging. `change-lifecycle`'s
  grooming (groom.md steps 5 and 6) allows that question and commits the retro log with the
  plan.
- `exploratory-testing` (B-152): SFDPOT (structure, function, data, platform, operations,
  time) to choose what to vary, within the scope the brief sets.

## Demo
No product change. The texts as applied are quoted in design D1 to D4.

## Gates
Last full gate (after round 2's fixes): ok uv sync; ok ruff check; ok ruff format --check;
ok mypy; ok pytest --cov (100% branch coverage); ok traceability; ok openspec validate (16
passed). 7 of 7 gates passed. The `verify` task before the audit: 7 of 7, no TRIGGER. QA pack
(`qa-end`): 218 scenarios: 218 passed, 0 known, 0 failed, 0 fixed?; 0 open defects, 0
blocking.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor (2 runs) | opus / high | 8 (3 major, 5 minor) | 8 | 0 | 0 | 0 |
| qa-engineer (1 run, R-60) | haiku / high | 0 (2 observations) | - | - | - | - |

## Findings
Prompt-auditor, round 1:
- F-01 contradiction major: the retro asked the user mid-retro, against `change-lifecycle`'s
  rule on when to ask; auto-fixed (the request moves into the grooming's plan brief).
- F-02 ambiguous-instruction major: "invoked" would mark skills loaded by path or by
  `skills:` as unused; auto-fixed (those loaders excluded).
- F-03 duplicate-drift minor: SFDPOT restated the scope rule with another condition;
  auto-fixed (points to Scope of a run).
- F-04 core-leak minor: this product's data in the SFDPOT examples; auto-fixed (generic).
Round 2:
- F-01 unfollowable-step major: the report would arrive with the answer to the brief it
  should feed; fixed under L-70 (see Decisions made for you).
- F-02 ambiguous-instruction minor: no record when the report does not come, and groom.md's
  commit list left the retro log out; auto-fixed (`skill-doctor: not run`; groom.md step 6).
- F-03 ambiguous-instruction minor: a partial copy of the loaders list; auto-fixed (points to
  `skill-authoring`'s list).
- F-04 ambiguous-instruction minor: "gaps your brief names" narrower than Scope of a run;
  auto-fixed ("the scope your brief sets").
QA observations: `/skill-doctor` is not in the project tree (it is a Claude Code built-in);
the design's D2 wording differed from the skill's (fixed with round 1).

Decisions made for you:
- Round 2's major F-01 was fixed rather than held for G2 (VERIFY fixes only a second round's
  minor findings): it is reversible text and L-70 takes the Lead's recommendation; the fix
  uses only reports already in the retro log, so it needs no extra stop.
- Both rounds' fix texts came from a `drafter` run (more than two fixes on Lead-only files).
- No code-reviewer and no mutation run: the diff holds only skill text.

Process: no time-box overrun (0 of 6 runs). The watchdog ran for the whole unattended
stretch; no notice failed. Reinstalls: none.

## Maker edits to watched paths
None: no maker ran; the Lead edited `.claude/skills/tdd-red-green/SKILL.md`,
`.claude/skills/team-retro/SKILL.md`, `.claude/skills/exploratory-testing/SKILL.md` and
`.claude/skills/change-lifecycle/groom.md`.

## Decisions for you
None.

## Team cost
Agents: drafter 3 runs $0.30; prompt-auditor 2 runs $0.95; qa-engineer 1 run $0.02. Total
$1.27 over 6 runs. Lead session $13.91 (it also closed offload-verify-checks and ran the
whole-spec review of 2026-12-08, so it overstates this change).

KPIs of tune-team-skills:
- Turnaround: 8 min from G1, estimate 5-15: met
- Cost per change: $15.18 (agents $1.27, Lead session $13.91), estimate $5-7: not met. Cause:
  the session figure holds offload-verify-checks' CLOSE and the whole-spec review; the
  change's own agents cost $1.27.
- Escaped defects: counted at retros, once found
- QA pack time: no qa-end pass recorded (the `qa-end` call ran in the background: 106 s)
- QA engineer time: 1.0 min: met (≤ 20 min)
- Lead's share of cost: 92%: not met (≤ 50%). Cause: a Lead-lane change with no maker run,
  and the session's other work.
- Time-box overruns: 0 of 6 runs: met

Estimate against actuals: size small (as estimated, 4 files); cost $15.18 against $5-7,
outside (above, for the cause above); time 8 min against 5-15, inside.

## Tier changes
None.

Accepted by the Lead under L-70.
