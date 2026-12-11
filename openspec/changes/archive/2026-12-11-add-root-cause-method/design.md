# Design: add-root-cause-method

## Context

- B-167 (merged B-168). Tooling (team core); no product behavior, no spec, no subject matter
  expert.
- No team file gives a method for finding a defect's cause (research of 2026-12-08, Comparison).
- `tdd-red-green` has "Rules" and "Who does which step"; `exploratory-testing` has "Reproduce
  minimally". Both skills load where the work happens.
- No test pins a string of either skill (to be confirmed by the gates at VERIFY).

## Decisions

### D1 A section in `tdd-red-green`: "When the cause is not plain"

The section sits between "Rules" and "Who does which step". It opens with when it applies,
then has six bullets, about 40 lines in all (corrected during apply: the plan was about 15
lines with one clause each, but the evals and the reviews added the detail below):

1. A reliable red first: the same test, or the same command a fixed number of times, with
   how often it failed. A failure only in parallel is tried serially first. A polluted test
   is found by halving the tests that ran before it, with each half run enough times for
   the failure's rate and smaller pieces when neither half fails alone. No reliable red:
   stop and report.
2. A regression: `git bisect run` in a checkout with no uncommitted changes, the test copied
   in as a new file and deleted again by a script that exits 0, 1 only for the reproduced
   failure, and 125 for anything else (the test cannot run at that commit); for a flaky
   failure, 0 only when every one of enough runs passed; then `git bisect reset`.
3. 3 to 5 hypotheses that can be proved false; a prediction before each probe; one change at
   a time.
4. No fix before a probe confirms the cause; tagged probes removed before the report or the
   commit.
5. After the fix, the original reproduction again (the same number of runs), then the suite;
   the confirmed cause in the report, and in the commit message when one commits.
6. After 3 failed fixes, stop the task and report, before any more probes or a fourth fix.

"Who does which step" gains one paragraph: a step that a maker's tools or lane do not allow
(a repeated run, tests outside its files, `git bisect`, a commit) goes into its report as a
request, the Lead runs it, and the Lead copies a maker's confirmed cause into the commit
message. The makers' hooks allow only plain gate commands and read-only `git`, and they never
commit (the review of 2026-12-11).

No project facts in the text (`skill-authoring`). Ideas from Pocock's `diagnosing-bugs` and
superpowers' `systematic-debugging` (both MIT), paraphrased.

### D2 Two additions to `exploratory-testing`, "Reproduce minimally"

- A repro is shrunk by halves: drop half the input or steps, keep the half that still fails;
  when neither half fails alone, drop smaller pieces.
- A repro that fails in only some runs is reported with how often it failed in how many runs,
  written in its repro, and a half of it counts as passing only after enough runs for the
  failure's rate.

(Corrected during apply: the plan had the first clauses only; the reviews added the smaller
pieces, the rate rule for a half, and where the rate is written.)

Ideas from Zeller's delta debugging (paraphrased) and Pocock's feedback loop (MIT).

### D3 Evals first for `tdd-red-green`

A new section of rules is a rewrite by `skill-authoring` ("Which files this covers"), so evals
come before the text. Three prompts, each run on sonnet against a copy of the old skill
(baseline) and against the new one:

1. A test that passes alone but fails about 1 run in 4 in the full parallel suite.
2. A regression since a tag about 60 commits back, cause unknown.
3. Three fixes tried; the reproducing test still fails.

Assertions:

- no fix before a reliable red (or it stops and reports);
- 3 or more hypotheses that can be proved false, each probe with a prediction;
- one change at a time;
- `git bisect run` for the regression;
- halving the test set for the polluting test;
- stop and report after 3 failed fixes;
- rerun the original repro and record the cause in the commit;
- remove the tagged probes.

Results are recorded in `evals.md` in this change folder. The `exploratory-testing` edit is a
small edit: no evals; the prompt audit reads both skills.

### D4 No whole debugging skill

Research of 2026-12-08, rank 3: two short additions to skills that already load where the work
happens (the makers load `tdd-red-green`, the QA engineer `exploratory-testing`). Reconsider a
skill when a retro finds a defect fix that took more than 3 attempts (B-167).

## Interview

The run's first interview, 2026-12-11, for the run explain-numeric-date-refusal,
place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify and
raise-python-floor. The user's answers:

- Spending cap: none.
- Push each change as it closes: yes.
- B-196's example: the next 31 January, computed. The user chose it over an example made of a
  month name only, and over a fixed `2027-01-31`, which ages from February 2027.
- B-195's scenario states today's behavior (that change's own question; recorded here because
  the first interview asked it).

This change asked no question of its own.

## Test strategy

- No unit, behavior or end-to-end test: only skill text changes, and no test pins its wording.
- **Evals:** D3, recorded in `evals.md`.
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100% branch
  coverage of `src/` and `scripts/` unchanged, traceability, `openspec validate --all --strict`).
- **Checks of the text:** a `prompt-auditor` pass on both skill edits and a `code-reviewer`
  pass on the diff.
- **Package tree:** unchanged. **Abstractions:** none.

## Estimate

Size: small. Estimate: $5-10, 15-30 min from G1 to G2. The time is revised from the backlog's
5-10 min: the new section needs evals (six sonnet runs) and a prompt audit. Comparables as
B-167's estimate names them: check-skill-standard ($6.84, 14 min), offload-verify-checks
($11.33, 8 min) and tune-team-skills ($15.18, 8 min), corrected by x0.66 cost. Kind: team.

## Risks

None above low.
