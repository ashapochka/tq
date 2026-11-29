# Proposal

## Why

The test engineer is the team's costliest maker: 49 runs for $25.58 since 2026-11-26, with
the 4 runs above 40 model calls at 34% of that (review-test-suite, M5). The review found two
causes. The brief gives paths only, so the agent explores: its costly runs held 127k to 133k
tokens of context before the first edit, against 21k to 33k for runs whose briefs named
the files (TE-F01). And task groups were too large for one run: one group of 37 files cost
$3.55, and the 9 merged-group runs cost $7.75, 30% (TE-F02). Smaller causes add to it:
whole-suite and `-rA` runs inside a run (TE-F03), 26 commands the hook denied in 6 runs with
no replacement known (TE-F04), lint not rerun before handing back and a follow-up that
resumed a 300k-token run (TE-F05), and many edits of 1 to 3 lines each (TE-F06). The user
accepted these as B-74 and B-76, and at the PROPOSE interview extended the brief rule to the
software engineer.

## What Changes

- **The Lead's maker briefs name what the run needs.** BUILD's test-engineer brief names the
  test files to write or change, the helper and step modules to reuse, the design sections
  and the signatures the tests call. The software engineer's brief names the source files to
  change, the design sections and the signatures. Each task group in the tasks file names
  those files, so the brief can copy them.
- **The makers read what the brief names, and widen only with a reason.** Both agent files
  say to read the brief's files and sections, to read further only with a stated reason, and
  to list each widening in the report (a new `Widened` line), so that the Lead can see which
  briefs fall short.
- **The makers run only their own files, compactly.** The test engineer runs its own test
  files with `-q --tb=line -rf`, never the whole suite or `-rA` (the Lead's `red` task does
  that). The software engineer runs its red tests the same way, then the gate command once.
- **A table of the commands the hook denies, each with a replacement that works,** in both
  maker agent files (`git ls-files`, `pytest --collect-only`, `sed -n`, a double-quoted
  `grep`, pipes, `2>&1`, `cd`). A new unit test feeds every denied command to the maker
  guard (it must be denied) and every replacement (it must be allowed), so the table cannot
  drift from the guard (the user's choice at the interview).
- **Lint and edit habits.** Before handing back, a maker formats and lint-fixes its own files
  with `ruff format` and `ruff check --fix` (the guard has allowed these inside the lane
  since fix-lead-commands; the agent files still forbade them), then fixes the rest by
  editing. It writes a new file in one call and changes an existing one in few, larger edits.
- **A test-engineer run holds about 8 test files at most.** The lifecycle's grouping rule
  (PROPOSE step 3) caps a run at about 8 test files, for one group or merged ones, and splits
  a mechanical migration (the same edit across many files) into one run per test layer. The
  figure replaces the "about five test files" of the splitting rule, which named only merged
  groups and did not stop the 37-file group.
- **A follow-up goes to a fresh run.** BUILD step 5 starts a fresh maker run for a rerun or a
  follow-up unless the finished run was short, since a resumed run re-reads its whole context.
- **A lesson on trial.** L-44 records the practice, with R-05 measuring context before the
  first edit, calls and cost per maker run against the review's figures.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change edits only the team's instructions, one test and the records. `tq`'s
behavior and specs are unchanged.

## Impact

- Backlog: B-74, B-76
- Tests (test engineer): the new `tests/unit/test_maker_commands.py`.
- Instructions (Lead): `.claude/agents/test-engineer.md`, `.claude/agents/software-engineer.md`,
  `.claude/skills/change-lifecycle/SKILL.md`.
- Records (Lead): `docs/team/profile.md` (the new test joins the watched paths),
  `docs/team/lessons.md` (L-44), `STRUCTURE.md` if it lists the test, `BACKLOG.md`,
  `PLAN.md`, `docs/team/estimates.md`.
- Not changed: the guard scripts and the hooks (B-84, allowing `git ls-files` and
  `--collect-only`, stays parked: the user said "not now"), settings and permissions, the
  tiers (the test engineer's sonnet / low trial continues).
- Decisions: none. ADR-19's lanes are unchanged; the table only describes them.

## Assumptions

- Subagents receive the project instructions (`CLAUDE.md`) at start, so the agent files stop
  telling the makers to read them again.
- The 8-file cap is the review's figure (TE-F02), which the user accepted as B-76.
- A maker's edited agent file takes effect from the next session (L-37): this change's own
  test-engineer run uses the agent as loaded, briefed in the new way by the Lead.
