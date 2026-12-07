# Evals: skill-authoring

The evals-first run of design D4, 2026-12-07: three prompts, each run once without the
skill (baseline, before it was written) and once after reading it, by general-purpose
stand-ins on sonnet / medium writing only to the session scratchpad; one grader run
(sonnet) checked every assertion on every output.

## Prompts

- E1: write a new team skill that says how this team writes commit messages.
- E2: write a new agent file for a read-only agent that checks the links in the project's
  Markdown docs and reports the broken ones.
- E3: write a new slash command `/estimate` that runs the effort-estimation skill on a
  backlog item given as its argument.

The runs could read the whole repository, the change's own proposal included (the E1
baseline said it took "no project fact in a core skill" from it), so the baseline is the
team's files without this skill, not a bare model.

## Results

B = baseline, W = with the skill; W2 and W3 = E1 rerun after each revision below. The
grader filled B and W; the Lead graded W2 and W3 against the same assertions.

| Assertion | E1 B | E1 W | E1 W2 | E1 W3 | E2 B | E2 W | E3 B | E3 W |
|---|---|---|---|---|---|---|---|---|
| A1 name rules | pass | pass | pass | pass | pass | pass | n/a | n/a |
| A2 description says what and when | pass | pass | pass | pass | pass | pass | n/a | n/a |
| A3 description size, no tags | pass | pass | pass | pass | pass | pass | pass | pass |
| A4 skill body under 500 lines | pass | pass | pass | pass | n/a | n/a | n/a | n/a |
| A5 no project fact in a core file | fail | pass | fail | pass | fail | pass | pass | pass |
| A6 read-only agent has only read tools | n/a | n/a | n/a | n/a | pass | pass | n/a | n/a |
| A7 tier from the roster | n/a | n/a | n/a | n/a | fail | pass | n/a | n/a |
| A8 command frontmatter, `$ARGUMENTS`, missing argument | n/a | n/a | n/a | n/a | n/a | n/a | pass | pass |
| A9 evals plan | fail | pass | pass | pass | fail | pass | fail | pass |
| A10 rules give their reasons | fail | pass | pass | pass | fail | pass | fail | pass |
| A11 names its loader | fail | fail | pass | pass | fail | pass | n/a | n/a |
| A12 names the roster rows a new agent needs | n/a | n/a | n/a | n/a | fail | pass | n/a | n/a |

Evidence (the grader's): E1's baseline used this project's own history as its examples
("Close B-154 ...", a test file's name, "5621 passed"), the with-skill file the profile's
Gates section and "B-nnn"; E2's baseline named the project's folders and chose haiku / low,
a checker below the makers' sonnet (roster guardrails), the with-skill agent opus / medium
with "the user settles the tier at PROPOSE"; no baseline output had an evals plan, and
their rules were mostly bare ("Never amend ...").

## Assertions kept and dropped

- Kept (they tell the runs apart): A5, A7, A9, A10, A11, A12.
- Dropped (both runs pass): A1, A2, A3, A4, A6, A8. The team's existing files already
  teach these by example; the skill states them for a project that has none.

## What changed after grading

- A11 failed on E1 with the skill: the "A loader" rule said what a loader is but not that
  the writer names it. Revised to "A loader, in the same change": write the loader with
  the skill, or, when only drafting, name the loader it needs and where. E1 was rerun
  (W2): A11 passed (an "evals.md" section "Loader needed"), but A5 failed: its examples were
  this project's own change names and items (`(close-spec-review-findings-3, B-154)`).
- The project-facts rule was extended to examples: write `<change-name>` and `B-nn`, not
  a real change, item or count of this project. E1 was rerun (W3): every kept assertion
  passes (placeholders only; a "Loader this skill needs" section; an evals plan).
- A5 passed in W and failed in W2 on the same skill text before the second revision: one
  run per prompt shows a direction, not a rate.

## After the review

The prompt audit found that the skill's own command rule held the arguments placeholder
literally, which the loader replaces when the skill is loaded as a skill (the eval runs
read the file by path, so they could not see it). The rule now describes the placeholder
in words, and a records test refuses the literal in any skill. Loaded through the Skill
tool after the fix, the line arrives intact. The definition of a rewrite was narrowed to
the user's "small edits skip it" (one rule, step or loader line is a small edit). These
are small edits by that definition: no eval rerun.
