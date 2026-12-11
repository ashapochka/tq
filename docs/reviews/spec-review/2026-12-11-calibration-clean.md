# Spec review: calibration-clean, 2026-12-11

- run: `[apply-retro-12-proposals] spec review`, spec-reviewer (a stand-in: general-purpose following the agent file edited in this session), opus / medium
- specs: `tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 1, archives-since-last-review 1

## Report

Scope: one spec, read in full: `tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md` (36 lines, 2 requirements, 5 scenarios). No delta and no main spec were in scope. The mechanical candidates were all `none`.

Verdict: clean. I found no defect I could support with a quote.

I checked each category against the spec text:
- vacuous-scenario: "Refused rename changes nothing" (lines 21-24) and "Blank name" (lines 33-36) each have an "unchanged" outcome. Each also has a positive, observable outcome: "the system exits with status 1" and "the command exits with a non-zero status". So neither passes before the feature exists.
- implementation-leak: none. No storage, class, library or file layout is named.
- overlap-or-contradiction: "Unknown ID refused" and "Refused rename changes nothing" share the WHEN "the user renames note 99". Their outcomes complement each other (an error naming the ID, and nothing renamed) and do not disagree. That is working redundancy, not a defect.
- cohesion: one job, renaming a note, with its two refusals.
- coverage-gap: every requirement has a failure case:
  - Rename: unknown ID (lines 16-19), and an apostrophe edge (lines 26-28).
  - Blank names: the blank case itself (lines 33-36).
  Each SHALL clause has scenarios.
- ambiguous-wording: "blank name" can be decided by a test, since in its usual sense it covers both empty and whitespace-only. "non-zero status" is decidable too, even though the other requirement says "status 1". The scenarios give no GIVEN, but the scenario names ("Unknown ID refused", "Note renamed") fix the state a test must set up. I dismissed this as style, not a defect.
- terminology-drift: the spec says "the system exits" in one place and "the command exits" in another (lines 19 and 36). Both name the same single actor, so this is a style preference and I did not report it.
- stale-purpose: the Purpose, "Renaming a note by its ID, and refusing an unknown ID or a blank name.", matches both requirements.

No findings.

Known and accepted: none given for this run.

Widened to:
- `openspec/specs/*/spec.md`: one count of GIVEN and WHEN lines per spec, to check whether scenarios without a GIVEN go against the project's usual style. Most main specs use GIVEN. This did not change the verdict.

## Work record
- backlog: B-204
- tasks: none
- findings: none

## Decisions

No findings.

Result: pass
