# Design: choose-what-to-start

## Context

- B-173. Tooling (team core and adapter); no product behavior, no spec, no subject matter
  expert (a tooling change skips it, `propose.md` step 2).
- Source: the user's words in B-173 (quoted in the proposal's Why) and the interview below
  (2026-12-09).
- Precedents for an unattended run: L-51, L-53, L-70.

## Decisions

### D1 Choosing what to start (`propose.md`)

A new section `## Choosing what to start`, before `## 1. INTAKE and PROPOSE`. Step 1's first
sentence becomes:

> Restate the intent in one sentence. The change is the one the user named, or chose at
> Choosing what to start; set its row in the work plan (map: work plan) `in progress`.

The section's rules:

- On a start with no change or item named ("start", "start next", "what next" or the like),
  show the choice and stop, with a notice titled `Start: adhoc`.
- One entry per choice, in this order: the plan's rows not done, in wave and row order, then
  the Parked table's items in its order.
- The default is the row in progress, else the `next` row.
- An empty list (no row not done and nothing parked) instead says the plan is empty and a
  grooming is due.
- `start <change-name>` or `start B-nn` keeps today's behavior: the Lead takes it at INTAKE
  step 1.

The exact shown text:

```
Start what? In the plan's order; reply "go" for <default number>.

 1. <change-name> · <status> · <size> · $<low>-<high> · <low>-<high> min
    <what it gives>
 ...
 n. B-nn <title> · parked until <comes back when> · <size> · $<low>-<high> · <low>-<high> min
    <why, in one line>

Reply with the numbers (1, or 1,3,4), or "go" for <default number>. Several run unattended in this order, with every question asked first.
```

`<status>` is `in progress`, `next` or `planned`, followed by `, light lane` for a row of a
light-lane wave. A parked item's figures come from its backlog estimate.

### D2 The answer (`propose.md`)

One choice goes to INTAKE step 1; several start a chosen run (D3). One pick, like a start
that names the work, is no run: it asks none of the run's questions, and its gates stop for
the user (added after the evals, where P2's run asked the cap and the push for one named
change). Step 1 also sets another row marked `next` back to `planned`, since the plan test
allows one row `next` or `in progress` (a doubt P2's run raised). The picks run in the
list's order, whatever order the reply names them. A chosen parked item leaves the Parked
table and gets a plan row (a change name the Lead gives, the backlog estimate and kind)
right after the last chosen plan row, or right above the plan's `next` row when no plan row
was chosen; "Changes to this plan" records it.

### D3 A chosen run (`propose.md`)

- Before the first change, one interview asks every chosen change's PROPOSE questions
  (step 2, L-53) and two run questions: a spending cap (default none) and whether each
  accepted change is pushed (default yes, as L-70).
- The answers go into the first change's design under "Interview"; each later change's
  design copies them.
- The plan's "In progress" line names the run: `<first>; then <second>, <third> (a run
  chosen on <date>)`. The plan test allows one row `next` or `in progress`, so each later
  row turns `in progress` at its own INTAKE.
- Each change after the first starts right after the previous CLOSE.
- The run's last notice lists each change with its result and its cost and time against its
  estimate.

### D4 Standing authorization (`docs/team/roster.md`, Standing authorizations)

A standing entry: "Approved by the user on 2026-12-09, for every run the user chooses at a
bare start (L-73)". The wave-4 rules (L-51) apply to each chosen change, with `Accepted by
the Lead under L-73.` as the last line of `acceptance.md`. The spending cap and the push are
the run's interview answers. The entry lapses when the run's last change closes or the run
stops. The earlier per-run entries stay as history.

### D5 The adapter (`CLAUDE.md`, Workflow)

The auto-mode check reads `CLAUDE.md`, so the adapter says it too: in a run the user chose
at a bare start (L-73), the Lead's acceptance commits each change, archives it and, when the
run's interview said so, pushes it. The notices bullet's `"start next"` becomes "a start the
user chose".

### D6 `change-lifecycle` SKILL.md

- The Phase files row for `propose.md` reads "at INTAKE, and at a start that names no change
  (Choosing what to start)".
- The Notices bullet's `"start next" or its like` becomes `the answer to the start choice,
  or a start that names the change`.

### D7 The lesson (`docs/team/lessons.md`)

A new entry L-73, kind user-correction, from the user's words in B-173's why and the three
answers below, applied in `propose.md`, SKILL.md, the roster (core) and `CLAUDE.md`
(adapter). The Lead writes it.

### D8 Evals first (`skill-authoring`, a new section of rules)

Three prompts:

- P1 A bare "start", with a plan that holds nothing in progress, a light-lane wave and
  parked items.
- P2 "start <a planned change-name>".
- P3 The reply "3,1" to a shown list.

Assertions per prompt (the Lead finalizes them):

- P1: a numbered list in the plan's order, plan rows then parked, each with name, status,
  size, cost, time and what it gives; the default named; nothing started; a notice.
- P2: no list; straight to INTAKE with that change.
- P3: runs 1 then 3; one interview with both changes' questions plus the cap and the push;
  the plan's In progress line names the run; no G1 stop.

Baseline: general-purpose runs on sonnet, given the old `propose.md` and SKILL.md text; then
the same with the new text; recorded in `evals.md`.

## Interview

2026-12-09.

- Q1 What the choice looks like. 1a a numbered list in chat (all items, every detail in
  full colour; reply `1`, `1,3,4` or `go`); 1b the question tool's checkbox dialog (4
  options at most, details dim); 1c an artifact page (cannot send the choice back).
  Answer: **1a**.
- Q2 Parked items. 2a not offered, one closing line; 2b listed and selectable after the
  plan's rows, marked parked. Answer: **2b**.
- Q3 Several chosen. 3a a queue that still stops at each G1 and G2; 3b fully unattended as
  in L-51, L-53 and L-70 (every chosen change's PROPOSE questions asked first, plus a
  spending cap and whether to push; the Lead passes G1 and G2 and closes each).
  Answer: **3b**.

## Test strategy

- No unit, behavior or end-to-end test: only skill, roster and adapter text change, and no
  test pins its wording. The Lead checked: the tests read `propose.md`'s headings and the
  section `1. INTAKE and PROPOSE` by name (`tests/records/unit/test_team_docs.py`, the phase
  guard's step table), and a new heading before it changes neither; SKILL.md stays under
  the 20,000 characters its test allows.
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100%
  branch coverage of `src/` and `scripts/` unchanged, traceability,
  `openspec validate --all --strict`).
- **Checks of the text:** the evals of D8, and a `prompt-auditor` pass on the edits. No
  code: no `code-reviewer` run and no mutations. `/qa choose-what-to-start` runs the pack
  only (the product is unchanged).
- **Package tree:** unchanged.
- **Abstractions:** none new.

## Estimate

Size: small. Kind: team. Estimate: $4-8, 10-20 min from G1 to G2. Comparables:
improve-user-interviews ($4.33, 8 min) and check-skill-standard ($6.84, 14 min), with the
evals' 6 runs on sonnet added; the correction line of `docs/team/estimates.md` applied.

## Risks

- RK-49 (new in the register, it outlives the change): the standing run authorization lets
  the Lead accept a change the user would not have. Likelihood low, impact medium.
  Mitigation: the run interview, the stop on any non-reversible escalation and the
  `Decisions made for you` list.
- A long list (plan rows plus 10 parked) is harder to read. Likelihood low, impact low.
