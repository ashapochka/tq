# Design: offload-verify-checks

## Context

- B-161. Tooling (team core); no product behavior, no spec, no subject matter expert.
- Retro R-10: the Lead's share was 68%, VERIFY about 36% of the Lead's cost; each Lead call
  re-reads about 200,000 tokens on opus.
- Today `verify.md` (Mutations bullet, line 63) has the Lead run each mutation the code
  reviewer proposed, as `mutation-spot-check` ("Running one (the Lead)") describes; line 88
  has the second round prove each test fix by a mutation. Its triage paragraph has the Lead
  write fixes for findings on skill text. `agents.md`, Starting agents, already lets a draft
  for a file outside the drafter's lane come as text.
- Phase guard (read-only check of `scripts/guard_phase_steps.py`): an `Agent` or `Task` start
  whose description matches `[<change>] <role>` yields a step `Step("agents.md")` (line 157,
  non-makers), so a general-purpose agent started in VERIFY is an agent start that the guard
  holds until `agents.md` is read. No guard change is needed.
- Tests: `tests/tooling/unit/test_guard_phase.py` and `test_guard_makers.py` mention
  "mutation" only in comments about their own mutations, and name `verify.md` only as a file
  to read; no test pins a string of `verify.md` or `mutation-spot-check`. No test changes.

## Decisions

### D1 The mutation run (`verify.md`, Mutations bullet; `mutation-spot-check`, Running one)

The Lead no longer applies mutations itself in VERIFY. It starts one run, named
`[<change-name>] mutation`, of a general-purpose agent with model sonnet and the Agent tool's
`isolation: "worktree"`, in the background with its time box (KPI record `other`, 20 min),
for all of a round's mutations together: the code reviewer's proposed ones, and in a second
round the mutations that prove each test fix.

Its brief gives:

- the main working tree's path;
- each mutation as `path:line | the change | the test expected to fail`, with the reviewer's
  prediction;
- the instruction to first make its worktree equal to the main tree's working state (the
  change is uncommitted until CLOSE, and a worktree starts from HEAD): copy every file that the
  main tree's `git status --porcelain --untracked-files=all` (run by the Lead, its lines given in
  the brief) lists as modified, added or untracked into the same path of the worktree, delete those listed as deleted, then run `uv sync`;
- a baseline before the first mutation: report the `git status` of its worktree, and run each
  named test once without a mutation; each must pass, otherwise stop and report that the
  worktree does not match;
- the instruction to follow `.claude/skills/mutation-spot-check/SKILL.md`, Running one, steps 1-5, in its worktree
  only, never touching the main tree;
- the report: one line per mutation, `CAUGHT | SURVIVED | CAUGHT BY ANOTHER TEST`, with the
  failing test id and its failure line, plus the three work-record lines
  spelled out (`- backlog: <IDs>`, `- tasks: none`, `- findings: none`).

The Lead reads the report and triages: a survivor is a confirmed `test-weakness`. The run may
overlap the reviewers and the QA pass, since it changes nothing in the main tree.

Corrected after the trial run and the prompt audit (F-01 to F-04): the run cannot run git
against the main tree (the worktree guard refuses it), so the Lead gives it the lines of
`git status --porcelain --untracked-files=all`; the copy keeps the Agent tool from removing
the worktree, so the Lead removes the worktree and its branch when the run reports;
`.gitignore` leaves `.claude/worktrees/` out, so the folder never reaches git status, the
gate's test-set selection or a fingerprint; the brief names the skill by its path and spells
out the work-record lines; `mutation-spot-check` step 5 compares the restored file with its
saved copy, since git shows the copied change as changed.

Unchanged: BUILD step 2's mutation for a test that closes a coverage gap stays the Lead's
(one mutation, mid-loop). B-163 assesses the runs at R-11.

### D2 Fix drafts of skill text (`verify.md`, triage paragraph)

For findings on files only the Lead may edit (skills, agent and command files, the team
records agents read: roster, profile, lessons, the map): when a round has more than two such
findings, the Lead starts one `drafter` run that returns, in its final report, for each
finding the exact old and new text (Starting agents already lets a draft for a file outside
its lane come as text). The Lead checks each and applies it with the Edit tool. One or two
such findings the Lead fixes itself: a drafter brief costs about as much.

### D3 Edits (Lead's lane; small edits, no evals, `skill-authoring` "Which files this covers")

- `.claude/skills/change-lifecycle/verify.md`: the Mutations bullet (D1), the triage
  paragraph (D2), and the second-round "prove each test fix" sentence, which points to the
  same run.
- `.claude/skills/mutation-spot-check/SKILL.md`: the heading "Running one (the Lead)" becomes
  "Running one (the Lead, or the mutation run it starts)", plus one line: in a worktree, make
  it equal to the main tree's working state first.
- `.claude/skills/change-lifecycle/agents.md`: only if it must name the mutation run's model
  (general-purpose, sonnet) beside the stand-in rule.

No script and no test changes (D4 and Context).

### D4 The phase guard

No change: see Context.

## Interview

2026-12-08, before the unattended run (L-70). For the mutation runs the user chose "a
general-purpose agent on sonnet in an isolated worktree, no new agent file", and added:
"based on the actual executions later on assess the need to introduce an agent or move the
model down" (B-163, at retro R-11).

## Test strategy

- No unit, behavior or end-to-end test: only skill text changes, and no test pins its
  wording (Context).
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100%
  branch coverage of `src/` and `scripts/` unchanged, traceability,
  `openspec validate --all --strict`).
- **Checks of the text:** a `prompt-auditor` pass on the skill edits and a `code-reviewer`
  pass on the diff.
- **Trial:** this change's own VERIFY runs its code reviewer's mutations (if any) through the
  new run.
- **Package tree:** unchanged.
- **Abstractions:** none new in code; the mutation run has one caller shape (VERIFY rounds 1
  and 2) and one brief.

## Estimate

Size: small. Estimate: $5-9, 10-15 min from G1 to G2. Comparables: check-skill-standard
($6.84, 14 min), calibrate-estimates ($9.82, 26 min), add-skill-authoring-skill ($12.51,
20 min) give $7-13 and 15-30 min; corrected by the estimates record's Correction line, cost
x0.66 and time x0.50 (`effort-estimation`, Range step 5).

## Risks

- R1 The worktree copy misses a file, and a mutation runs against the wrong code. Likelihood
  low, impact medium. Mitigation: the baseline step of D1 (the run reports its worktree's
  `git status` and each named test passes before the first mutation). No register entry.
- Nothing else above low.
