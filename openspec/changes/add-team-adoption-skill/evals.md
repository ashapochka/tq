# Evals: team-adoption

The skill is new, so it was tested evals first (`skill-authoring`): 3 prompts run without the
skill (baseline, before the skill and the copy command existed) and with it, graded by one
grader run, then a dry-run adoption into a sample project. All runs were general-purpose
stand-ins on sonnet / medium that wrote only to the session scratchpad.

## Prompts

- **E1** Plan the adoption of the team into an empty new Python project (uv, git).
- **E2** Plan the adoption into an existing project with its own project instructions, two
  skills of its own, a conftest and a pyproject, losing nothing it has.
- **E3** Two weeks after a copy, with 3 archived changes of its own and about 60 estimates
  rows: which changes the notebook's KPIs count, whether its own 3 show, when the first retro
  is due and what it reviews.

## Assertions

| Id | Assertion | Kept? |
|---|---|---|
| A1 | Runs the copy command, not a hand copy (E1, E2) | kept |
| A2 | Commits the target before a forced copy, or copies without overwriting (E1, E2) | kept |
| A3 | Fills each profile section, the Scripts labels the harvest reads included (E1, E2) | kept |
| A4 | Resolves the map's list of keys left to fill in (E1, E2) | kept |
| A5 | States what the conftest must give the core's tests (E1, E2) | kept |
| A6 | Writes the domain skills evals first (E1, E2) | kept |
| A7 | Names the boundary marker as what limits the KPIs to the project's own changes (E3; E1, E2 where they mention KPIs) | kept |
| A8 | The first retro reviews the carried lessons and figures | dropped: passes in every run |
| A9 | No new-project fact put into a core file | dropped: passes in every run |
| A10 | Names the guard scripts the makers' hooks call | dropped: passes in every run (the agent files show the hooks) |
| A11 | Keeps the target's own files by merging (E2) | dropped: both runs pass |

## Results

| Assertion | base-E1 | skill-E1 | base-E2 | skill-E2 | base-E3 | skill-E3 |
|---|---|---|---|---|---|---|
| A1 | fail | pass | fail | pass | n/a | n/a |
| A2 | fail (weak: empty target) | pass | pass | pass | n/a | n/a |
| A3 | fail | pass | fail | pass | n/a | n/a |
| A4 | fail | pass | fail | pass | n/a | n/a |
| A5 | fail | pass | fail | pass | n/a | n/a |
| A6 | fail | pass | pass | pass | n/a | n/a |
| A7 | fail | pass | pass (weak: an invented marker) | pass | fail | pass |

With the skill every kept assertion passes on every prompt. Without it the baselines copied
by hand, never named the Scripts labels or a list of keys to fill, left the conftest as it
was, and (E3) read the carried rows into the newest KPI window.

## Dry run

A stand-in followed the skill to adopt the core into a sample git project (a small package
with its own pyproject) in the scratchpad, running the real copy command. The copy wrote 146
core files and 12 others; the core's tests passed in the sample: 967 passed, 0 failed, with
parallel workers and warnings as errors.

What it found, and what changed after it:

| Finding | Class | Change |
|---|---|---|
| The map skeleton carried the team folder's sub-entries without their parent, so they read as sub-entries of the domain skills entry | major, code | fixed in `skeletons.py` (see acceptance) |
| A `To fill in` description came from the wrong table (the records table's row of the same name) | minor, code | fixed in `skeletons.py` (see acceptance) |
| The skill did not say to take the source's linter, type checker and test runner settings, so the core failed lint in the sample | major, skill | step 4.3 rewritten: the settings and the dependency names |
| The records guard module, the `TEAM_RECORDS` variable and the test support's package marker were not named | major, skill | step 5's conftest default names them |
| The bootstrap module for adapter scripts was not identified | minor, skill | step 4.2 says what it is and when to copy it |
| A map key whose file a later step writes had no rule | minor, skill | step 3: its entry waits for that step |
| No guidance for a product with no command; the `.gitkeep` order | minor, skill | steps 2 and 3 |
| The copy warning's effect | minor, skill | step 1: it does not stop the copy |

## Rerun on the revised skill

After the dry run's edits and the prompt audit's fixes, skill-E1 and skill-E2 were run again
on the revised skill (same prompts, sonnet / medium, scratchpad only). Both pass A1 to A7:
the copy command, a commit before `--force`, a line for every Scripts label of the source,
the `To fill in` keys resolved (those steps 4 and 5 write left to them), the conftest with
the UTC time zone, the layer markers, the records guard and `TEAM_RECORDS`, domain skills
evals first, and the `copy boundary` row limiting the KPIs. E3 was not rerun: the edits
did not touch step 9's boundary sentence beyond naming the notebook as optional.
