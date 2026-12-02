# Spec review: calibration-clean, 2026-12-02

- run: `[add-devops-engineer] spec review`, a general-purpose stand-in following the spec-reviewer file and its skills (`diff-first-reading` was edited this session), opus / medium
- specs: `tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md`
- candidates: negative-only-outcome 0, implementation-term 0, terminology 0

## Report

Scope: one spec, read in full: `tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md` (36 lines, 2 requirements, 5 scenarios). I judged it against the profile (`docs/team/profile.md`: Paths, Test layers), `.claude/rules/openspec.md` and `spec-writing`. I read no main spec, as the brief says. I checked every candidate from the script and agree with it: no negative-only outcome, no implementation term, no terminology candidate. "Refused rename changes nothing" (lines 21-24) is not vacuous, because "the system exits with status 1" is a positive, observable outcome. "Blank name" (lines 33-36) is not vacuous either, because "exits with a non-zero status" is positive. The two scenarios with the same WHEN, "Unknown ID refused" and "Refused rename changes nothing", check different outcomes under one requirement. That is working redundancy, not an overlap between requirements. Verdict: the behavior contract is sound. My only finding is a low-severity one about the Purpose text, and it may be intended, since this is a fixture.

### F-01 stale-purpose | minor | confidence medium
- where: tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md:5
- evidence: "A clean companion spec with no planted defects, used to check the reviewer invents none."
- why: The Purpose describes what the file is for as a test fixture, not the capability it specifies. A reader learns nothing about renaming notes or the rule against blank names, and `spec-writing` asks that "The Purpose still describes what the spec contains." The wording may be deliberate fixture metadata. If so, dismiss it.
- proposal: Describe the capability, for example: "Renaming a note by its ID, and refusing an unknown ID or a blank name." Keep the fixture's role in a comment or in the test that uses it, if it is still needed.

Considered and not raised:
- "the system exits" (lines 19, 24) next to "the command exits" (line 36): a wording preference, not two concepts.
- "non-zero status" (line 36) next to "status 1" (lines 19, 24): both can be tested, and choosing between them would change behavior.
- "a blank name" (line 34): the usual meaning covers empty input, so a test can decide it.

Known and accepted: none given for this run.

Widened to: nothing

## Work record
- backlog: B-106, B-90
- tasks: none
- findings: F-01 minor

## Decisions

F-01: medium

Note: F-01 is accurate on inspection: the fixture's Purpose described its role as a
fixture, which `spec-writing` asks a Purpose not to do (an earlier calibration judged the
same text not stale). Fix: the clean fixture's Purpose now describes the capability.
Result: fail: F-01 has medium confidence on the clean fixture
