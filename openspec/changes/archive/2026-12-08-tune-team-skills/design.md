# Design: tune-team-skills

## Context

- B-150, B-151, B-152. Tooling (team core); no product behavior, no spec, no subject matter
  expert.
- Source: research-team-skills ranks 5, 6 and 7, chosen by the user at its G2 (2026-12-07).
- Three skills each get one added bullet or sentence. No script reads their wording.

## Decisions

### D1 A test's boundary (`tdd-red-green`, Rules)

A new bullet after the hermetic-test bullet:

> A test goes through the code's public interface (a module's public functions, a command's
> `main`) and never replaces the code's own internals: it patches or fakes only what lies
> outside the unit under test (the clock, the environment, a subprocess, the network, a file
> location). Where the code looks up such an outside input through a function of its own,
> patching that lookup is allowed; patching a function that computes the result checks the
> patch, not the code.

Source: Matt Pocock's tdd skill (MIT), research-team-skills rank 5.

### D2 Skill cost at the retro (`team-retro`, step 5)

After the line-count sentence:

> In the grooming's plan brief (`change-lifecycle`, section 7, step 5; the user is asked
> there already, so no other stop), ask as one of its Questions that the user run
> `/skill-doctor` and paste its report with the answer. In the same brief, propose for
> deletion or merging each skill that the two newest reports already recorded in the retro
> log both show as not invoked and that has none of the loaders `skill-authoring` accepts
> (A loader, in the same change; a domain skill included). The report that comes with the
> answer is added to this retro's log entry (each skill's context cost and the skills shown
> as not invoked, with the period it covers) and counts from the next grooming; when the
> answer comes without it, write `skill-doctor: not run` in the entry.

Source: Claude Code skills docs, research rank 6.

### D3 SFDPOT (`exploratory-testing`, "Heuristics for corner cases")

A new last bullet:

> **SFDPOT**, to choose what to vary for an area the brief names: structure (what the product
> is made of: its files and stored data), function (what it does: each command), data (what
> it handles: each kind of input and stored record the specs name), platform (what it
> depends on: the OS, the terminal, the time zone), operations (how it is used: scripts,
> pipes, many commands in a row), time (when: clocks, ordering, timeouts). Use it within the
> scope your brief sets (Scope of a run).

Source: testland's exploratory-testing (MIT), research rank 7.

### D4 The grooming steps (`change-lifecycle`, groom.md)

Step 5, the Questions line of the plan brief:

> Questions: <each with "I recommend ... because ...", or "None"; after a retro, the
> `/skill-doctor` request (`team-retro`, step 5) may stand as a question of its own>

Step 6, the commit sentence:

> then commit the backlog, the work plan and the defect log (after a retro, also the retro
> log, `team-retro`, step 5) together, and push as Starting a change says (L-64).

Corrected after the prompt audit (round 1: F-01 to F-04; round 2: F-01 to F-04).

## Interview

None beyond the unattended run's (2026-12-08, L-70): the Lead passes G1 and G2, and no
question was asked for this change.

## Test strategy

- No unit, behavior or end-to-end test: only skill text changes, and no test pins its
  wording.
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100%
  branch coverage of `src/` and `scripts/` unchanged, traceability,
  `openspec validate --all --strict`).
- **Checks of the text:** a `prompt-auditor` pass on the three skill edits. No code: no
  `code-reviewer` run and no mutations.
- **Evals:** none; small edits (`skill-authoring`, Which files this covers).
- **Package tree:** unchanged.
- **Abstractions:** none new.

## Estimate

Size: small. Estimate: $5-7, 5-15 min from G1 to G2. Comparables: check-skill-standard
($6.84, 14 min), calibrate-estimates ($9.82, 26 min), offload-verify-checks ($11.33, 8 min)
give $7-11 and 8-26 min; corrected by the estimates record's Correction line, cost x0.66 and
time x0.50 (`effort-estimation`, Range step 5).

## Risks

- Nothing above low.
