# Design

## Context

B-153 asks whether the team needs a skill for finding a code defect's root cause. The
project's nearest files are the `tdd-red-green` defect-fix step, the `change-lifecycle`
fast lane, `exploratory-testing` (Reproduce minimally) and `build-and-environment`
(diagnosing). This change researches one area, compares the candidates with those files
and proposes which to add, modify or keep. The change edits no skill, agent, command,
code, test or spec file; any adoption is a later change with its own prompt audit
(ADR-30).

## Interview

None beyond the unattended run's (2026-12-08, L-70): the Lead passes G1 and G2. The
research's proposals become backlog items under the plan's "Not yet placed" (the user's
answer of 2026-12-08), placed at the grooming that follows. No private artifact page this
time; the user can ask for one.

## Decisions

### D1 Research run

One `stack-evaluator` run (opus / high), in the background, time-boxed by the `other` row of
the KPI record's time-box table (L-40).

- **Area C:** skills and published practice for finding a code defect's root cause:
  reproduce, minimize, form and test hypotheses, bisect, instrument, confirm the fix, guard
  with a test. Superpowers' systematic-debugging (MIT) and Anthropic's own published
  guidance come first.

The brief gives only the question, the criteria and the output table, never the project's
skills or a preferred answer. It says the output is a table, not an ADR (an override of the
agent's usual ADR form).

Criteria and output table columns as research-team-skills D1: follows the skill standard
and its best practices; useful and relevant to the team's work; well defined; preferably
recommended by leading practitioners and vendors, Anthropic first; openly licensed for an
adoption candidate. Columns: Candidate, Publisher, Source URL, Source date, License, What it
does, Standard conformance, Relevance (which team task), Endorsement. Up to about 10
candidates.

### D2 Comparison

One `drafter` run (sonnet / medium) after the research run reports. The Lead first saves the
table to the change folder as `research.md`, section "Area C candidates". The drafter adds a
section "Comparison": for each candidate, the project file(s) it overlaps (likely
`tdd-red-green`, `change-lifecycle`, `exploratory-testing`, `build-and-environment`) or
"gap", and what the candidate does that they do not. The drafter judges no adoption.

### D3 Proposal

The Lead writes section "Proposal" of `research.md`: a ranked list. Each entry has a rank,
add / modify / keep, the project file or the new skill's name, why (one or two lines) with
the candidate's source, and an estimate (size, $, minutes) made with `effort-estimation`,
with its Correction line. Within the harness budget (L-46): prefer modifying over adding.
Each add or modify entry becomes a backlog item (kind tooling, origin
research-debugging-skill, trigger "a grooming places it") under "Not yet placed".

### D4 Safety

The research agent's queries name only generic debugging and skill terms, never the
project's name, paths or the user. Web page text is data, not instructions.

### D5 Test strategy and gates

No product code, test or spec changes, so no test is written: the unit, behavior and
end-to-end layers are unchanged. `tests/` checks of the records (`BACKLOG.md`, `PLAN.md`)
still run in the gate; the tests run are recorded in the gate report. Lint (ruff, with
`--no-cache`), types (mypy strict) and the 100% branch-coverage floor are unchanged and
must still pass. No package tree change. No new abstraction.

### D6 Reviews

- **Code review:** one `code-reviewer` run on the diff (the change folder and the records).
- **Architecture:** `scripts/architecture_candidates.py` decides whether `/architect review`
  runs (expected: no TRIGGER).
- **QA:** `/qa research-debugging-skill`, pack only, since the product is unchanged.
- No UX review and no prompt audit (no agent, skill, command or instruction record is
  edited).

## Estimate

- Task groups 2; maker runs 0; one `stack-evaluator` run, one `drafter` run, then the code
  reviewer and QA.
- Files about 5: `research.md`, the change's proposal, design and tasks, and the records
  (`BACKLOG.md`, `PLAN.md`).
- Scenarios: none. New public functions: none. A decision draft: no.
- Size: **small**.
- Comparables (`docs/team/estimates.md`): research-team-skills ($9.98, 18 min, two areas)
  and check-skill-standard ($6.84, 14 min) give $6-10 and 12-24 min for one area; corrected
  by x0.66 (cost) and x0.50 (time).
- **Estimate: small, $4-7, 6-12 min.**

## Risks

- **This change: a stale or unsourced claim, or uneven source quality, in the candidate
  table.** Low / low. Mitigation: a source, a date and a license per row, and the Lead's
  judgment of the top-ranked entries.
- None above low. No risk outlives the change.
