---
name: team-adoption
description: How a project adopts the agent team core - run the core copy command, fill the profile and map skeletons it writes, write the adapter files the core needs (guards, settings, gate configuration, commands, test harness), then the first gates, the first change and the first retro. Use when a project without the team asks to adopt it, or a project that has it re-copies the core.
---

# Team adoption

The team is two halves (ADR-17). The core travels unchanged: the agents, the skills, the
carried records and the team's scripts and their tests, every map entry with the key
`team core`. The adapter is written for each project: the profile, the map, the project
instructions, the conventions, the commands, the settings, the guard scripts and the
gate configuration. A copy that leaves out one adapter piece the core calls fails at the
first run that calls it, so this skill walks every piece in order, with a check for each.

Start where this skill loads: a session of the source project (the one whose core you
copy). Do "Before you start" and step 1 there, giving the target as an absolute path.
Before step 1, create a branch in the target; commit there after each step, so a step that
goes wrong is one `git restore` away. After step 1's commit, stop and ask the user to open a
new session in the target and to ask it to continue `team-adoption` at step 2, giving the
source's absolute path (a stop that sends a notice when the source has a notifier,
`change-lifecycle`, Notices); from then on every path below that names no project is the
target's.

## Before you start

- The target is an existing folder under git, with a first commit and a clean tree. A new
  project gets its package manager's project file and one commit first.
- Ask the user, in one short round (and a follow-up round only for a branch an answer
  opens), written as `change-lifecycle`'s Asking the user says (`SKILL.md`, Starting a
  change), what the profile needs and the code cannot tell you: the product's name,
  command and one-line description; where its real data lives, if anywhere; who reviews
  the code and how deep; whether phone notices are wanted. Give the answers, with the
  source's absolute path, in the hand-off after step 1, so the target's session fills the
  profile from them (step 2).
- Note what the target already has at the paths the copy writes: skills or agents with the
  core's names, a map, a team folder. Step 1 refuses to overwrite them; decide per file
  before you force anything. The copy leaves the target's project instructions, test
  harness and settings alone; steps 4 and 5 merge the team's parts into them.

## Step 1: copy the core

From the source project's root, run the core copy command (profile: Scripts, `core copy`):

```
uv run python scripts/team/copy_core.py <target>
```

It copies the files git tracks under every `team core` path, writes the profile and map
skeletons, starts the run records empty (each CSV with its header, the retro log with its
format note, an empty retros-covered record), starts the domain skills folder with its
README, and appends a `copy boundary` row to the carried estimates record (ADR-41).

- When it refuses because paths exist, it names their count and the first one. Rename that
  file if the target owns it and the core uses the same path (a skill of its own with a core
  skill's name), then run the command again, until it copies or every path left is one you
  mean to replace. `--force` replaces them all and lists each as `replaced <path>`: use it
  only after committing the target, since the target's own profile, map, lessons and
  estimates are replaced too (ADR-41); afterwards restore from git what the target must
  keep.
- A warning about uncommitted core files does not stop the copy: it means the source had
  edits in progress, copied as they stood. Unless you meant to carry them, finish or stash
  them in the source, then either undo the copy in the target (restore and clean the new
  files) and copy again, or copy again with `--force` on the committed target.

Check: the command's last line names the skill; the target's diff holds only new files
(or, after `--force`, the replaced ones it listed). Commit.

## Step 2: fill the profile

The profile skeleton (`docs/team/profile.md`) has the source's sections, each holding
`to fill in`. Replace every one with this project's facts, and only facts: no rules, no
locations (the map holds those).

- Product: name, command, description, the reviewer's profile. A library or a product with
  no command of its own gets `none` for the command and one line on how it is used.
- Running safely: where the real data lives and how every command keeps away from it; how
  to run the product on a throwaway data directory.
- Gates: every gate command, in the order they run.
- Scripts: the skeleton lists the labels the cost harvest reads (it classifies the Lead's
  commands by them); add after them a line for every other label of the source profile's
  Scripts section, since the core's agents and skills cite them (profile: Scripts). Keep
  each label as written and give its command; for a script the project does not have yet
  (a QA runner before there is a product command), write `none yet` and the backlog item
  that adds it (the ported profile check accepts this form, step 5).
- Notices: the channel (`channel: none` when the user wants no phone notices; step 7), the
  secret file's path, which step 4.6 denies in every case, and, with a channel, the
  heartbeat, state folder and hooks lines of the source's section.
- Build and environment, Test layers: as the source's sections show.

Check: no `to fill in` is left; every label of the source profile's Scripts section has a
line; every script the section names exists, except the guard, gate and workflow scripts
step 4 copies, whose lines already give the command they will have.

## Step 3: fill the map

The map skeleton (`STRUCTURE.md`) has the source's key table, the entries of everything the
copy wrote, and a `To fill in` list of the keys no copied entry carries yet.

- For each key under `To fill in`, add an entry for this project's path with that key, in
  the map's entry form, then delete the line. A key with count `one` gets exactly one path.
- A key this project has no use for yet (a QA folder, a defect log) still gets its path: a
  folder key gets its folder with a `.gitkeep`; a file key gets its file, holding the
  heading and format note of the source's file and no entries; then write the entry. A core
  agent that cites the key then finds an empty folder or record, not a missing key.
- A key whose path is a file a later step writes (the guard scripts, the gate command, the
  checks of step 5) gets its entry in that step: leave its line under `To fill in` until
  then, so the map never names a path that does not exist.
- Describe every other tracked top-level entry of the project, as the map's intro says.

Check: every line left under `To fill in` is a key whose file step 4 or 5 writes; every
other key in the table has at least one entry.

## Step 4: write the adapter files the core calls

These are this project's own files; take the source's as a model, never as a copy to keep
unchanged. Each one below is called by something in the core.

1. **Guard scripts (map: guard scripts).** The maker agents' and the QA engineer's hooks call
   the hook guard with a mode per lane (`test-bash`, `test-write` and the like; read each
   agent file's `hooks:`). Copy the source's guard scripts and their tests, then set each
   lane's roots to this project's folders. Without them the first maker run fails at its
   first tool call. Check: the guard tests pass, and a sample write outside a lane is
   denied.
2. **Gate and workflow scripts (map: scripts).** The lifecycle calls the gate command, the
   lane fingerprint, the review diff and the workflow tasks by their profile labels. Copy
   the source's with their tests and adapt the paths; leave out what this project cannot
   use yet (a QA runner before there is a product command) and give its label `none yet`
   in the profile. An adapter script that imports a core module needs the source's small
   bootstrap module that puts the core's scripts folder on the import path (one of the
   source's check scripts, ADR-39 rule 3); copy it with the first such script.
3. **Gate configuration (map: build files).** The core was written and checked under the
   source's settings, so take them as they are, before the first gate run, or the core
   fails this project's gates without a fault of its own:
   - the linter's rule selection and format settings, with its source roots holding the
     test folder, the core's test folder, the scripts folder and the core's scripts folder
     (the core's scripts are a second flat import root, ADR-39);
   - the type checker in strict mode, its `mypy_path` holding the core's scripts folder;
   - the test runner's `pythonpath` holding the same four folders, its layer markers and
     its rule that any warning fails the run;
   - the development dependencies the core uses: `pytest`, `pytest-xdist`, `pytest-cov`,
     `ruff`, `mypy`, for the notebook `nbclient`, `ipykernel` and `matplotlib`, and for the
     code metrics `radon` (ADR-44), added with the package manager.
4. **Project instructions and conventions (map: project instructions, conventions).** Write
   this project's own: its gates, its workflow (the lifecycle, the rituals, the notices), its
   safety rules. Keep a target file that exists and merge the team's sections into it.
5. **Commands.** The source's slash commands name its own scripts in `allowed-tools`: write
   each one for this project's scripts, or leave it out until its script exists.
6. **Settings.** If the user wants phone notices (Before you start), the notifier's two
   hooks; in every case the rule that denies reading the notifier's secret file (profile:
   Notices). Merge into existing settings; never copy a local settings file.
7. **OpenSpec configuration (map: OpenSpec configuration)** and the specs folder, if the
   project has no spec workflow yet.
8. **The notebook (map: notebooks).** Copy the source's analytics notebook and its own test
   (the kernel tests entry outside the core's test folder), or leave both out until the
   first retro wants the charts; the core's notebook runner, chart module and their tests
   and fixtures came with the core. Keep the notebook dependencies of 4.3 in either case:
   the core's scripts import them.

Check: each file names only paths that exist in this project, and every script the
profile's Scripts section names exists. Commit.

## Step 5: the test harness

The core's tests (the core's test folder) travel with it, but the harness around them does
not: the test folder's conftest and the checks that keep the core reusable are adapter
(ADR-41 rule 8).

- **Conftest default.** The core's unit tests expect: the UTC time zone for every test under
  a `unit` folder; layer markers from the folder; no test writing the run records or the
  team folder's records. The source guards the last with an autouse fixture from a records
  guard module in its test support, and the core's records reader takes the
  `TEAM_RECORDS` variable as the records' home, which the tests set. Start from the
  source's conftest, copy its records guard module (and the test support folder's package
  marker), keep those three, and drop the product's steps.
- **Checks to port.** The source keeps the core reusable with tests that are adapter
  because they read its own records: the map's entry and key checks, the profile's
  sections, the project-term check over core files, the roster equal to the agent files.
  Port them early: until they run here, a core file edited for this project goes unseen.
  When you port the profile check, let it take a Scripts line whose value starts with
  `none yet` as naming no script, since step 2 writes such lines.
  The backlog item that decides which travel with the core is in the source's backlog.

Check: the core's tests pass here with the gate's own options (parallel workers included);
no line is left under `To fill in` in the map, and every key in the table has at least one
entry. Commit.

## Step 6: domain skills

The subject matter expert reads this project's domain skills (map: domain skills) and
answers "none" until there are some. Write them for this product's market, evals first
(`skill-authoring`), as the folder's README says, before the first product change that
consults the expert.

## Step 7: the notifier

If the user wants phone notices: run the notifier's `init`, and let the user fill the secret
file themselves; it lives outside the repository and no agent reads it (profile: Notices).
Otherwise leave the hooks out and check that Notices gives `channel: none` (step 2); the
lifecycle then skips the watchdog and the notices.

## Step 8: the first gates and the first change

Run every gate of the profile and read each exit status. Fix what fails in the adapter,
never in a core file: a core file that cannot serve this project is a finding for the
source's backlog, since the core must travel unchanged. Then run the cost harvest once
(an empty ledger is fine) and one small real change through the lifecycle, and check that
each maker is held to its lane, that its work record is harvested and that the change gets
its estimates row.

## Step 9: the KPIs and the first retro

- The carried estimates record ends in a `copy boundary` row. The KPIs, and the notebook's
  charts when the project has the notebook, count only rows after it, so they show nothing
  until this project archives its first change; that is expected. The rows above it stay
  comparables for estimates (`effort-estimation`).
- The retros-covered record starts empty, so the first retro comes due by its usual count
  of this project's own archives (`team-retro`). It also reviews what the copy carried:
  each lesson in the lessons record (keep, adapt or retire for this project) and the tier
  and time-box figures, which were set on the source's runs.
