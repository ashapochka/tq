# Change lifecycle: VERIFY

Part of the `change-lifecycle` skill; read it when the last task group passes.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

Contents:

- The checks, run in parallel: code review, architecture, demo, QA, UX, prompt audit,
  calibration, mutations (a mutation run in a worktree)
- Triage, the fixes (drafted by the `drafter` when many) and the reruns
- The second round

## 3. VERIFY

Run these, in parallel where they do not depend on each other:

- **Code review.** Run the `verify` task (profile: Scripts, workflow tasks) with `<base>`
  and a folder in the session scratchpad (the task creates it): in one call it runs the full
  gate command (the backstop for the narrowed runs of BUILD, ADR-36) and, when it passes,
  writes the full diff and its snapshot there with the review-diff command and runs the
  architecture candidates script. A gate that fails here goes to the maker of its lane
  (BUILD step 5), then run the `verify` task again; start no reviewer and no QA pass until
  it passes.
  `<base>` is the commit before the change's first commit, or `HEAD` if it has none. Start
  the `code-reviewer` agent with the change name, base, diff path, the paths of the change's
  proposal, delta specs and tasks, the design's path marked "sections by citation only",
  and whether an architecture review runs (the `verify` task listed a `TRIGGER` or not)
  (B-90). Every reviewer reads diff-first (`diff-first-reading`,
  L-14).
- **Architecture.** If the `verify` task listed a TRIGGER, run `/architect review
  <change-name>`.
- **Demo.** For a product change (section 1, step 2): once the `verify` task passes,
  record the demo that G2's Demo section shows, on a throwaway data directory (profile:
  Running safely), as a transcript in the session scratchpad: each command with its output
  and exit status, and the date and time it ran. Put the data directory's absolute path
  inline in front of every product command, never in an `export` an earlier command must
  reach (a failed `&&` link skips it, and the commands after a `;` run on the real data);
  when the path comes from a variable, set it in the same Bash call and stop before the
  first product command when it is empty or not an absolute path, since a variable set in
  an earlier call may be gone (L-76). Start the `subject-matter-expert` in mode
  `demo` with the transcript's path. Its findings are triaged with the others; a new
  feature it proposes is classed backlog. When a later fix changes what the transcript
  shows, record it again before G2; the expert reruns only when its own finding changed
  code.
- **QA.** `/qa <change-name>`.
- **UX.** When the diff touches the user-visible text paths (map: user-visible text), start the
  `ux-reviewer` with the change name, the diff file written for the code review, and the
  paths of the change's proposal, delta specs and tasks.
  When the change adds or changes what a notebook shows (a cell of a notebook in the
  notebooks path (map: notebooks), a chart helper, or a function whose output a cell
  shows), start a second `ux-reviewer` run on the notebook as a reader sees it rendered,
  as the notebooks' README opens it: run the notebook runner (profile: Scripts) with
  `--out` a scratchpad folder, and give the reviewer that file's path, the sections to
  judge and the limits the notebook decision sets for its cells (the notebooks' README
  names it), and ask for the exact presentation, consistent with the other sections
  (L-60). Text printed raw where the reader expects a table or a
  chart is a finding.
- **Prompt audit.** When the change edits agent, skill or command files, or the team
  records agents read as instructions (roster, profile, lessons record), or the project
  instructions, conventions and workflow configuration (map: project instructions, conventions):
  start the `prompt-auditor` with the change name, the diff of those files (written with
  the review-diff command's `full`, those paths after `--`, and a snapshot file of its own
  in the scratchpad), their paths, the path of the change's design, the path of the
  change's `evals.md` when it has one, and the tests that check the formats those files
  describe.
- **Calibration.** When the change edits the spec reviewer's agent file, a skill it names,
  or the spec-review command, run `/spec-review calibrate` after the prompt audit's fixes
  are made (L-35). When the agent file was edited during this session, its two runs are
  stand-ins (Starting agents). Hold the prompt audit's rerun until the calibration has a
  Result, so that a fix after a failed calibration joins that rerun (its diff since the
  snapshot) before the second calibration. A later fix to the spec reviewer's files or the
  calibration key recalibrates only when it changes what the spec reviewer is told or
  reads; that run counts as the second calibration.
- **Mutations.** Do not apply them yourself: start one run, `[<change-name>] mutation`, of a
  general-purpose agent on sonnet with the Agent tool's worktree isolation, in the
  background with the time box of the KPI record's `other` row, for every mutation the code
  reviewer proposed. A worktree starts from `HEAD` and the change is uncommitted, and the
  run cannot run git against the main tree: so give it the lines of `git status --porcelain
  --untracked-files=all` that you run in the main tree, its path, and each mutation as
  `path:line | the change | the test expected to fail` with the reviewer's prediction. Its
  steps: (1) copy each listed modified, added or untracked file from the main tree into the
  same path of the worktree, delete each listed deleted one, and run `uv sync`; (2) report
  the worktree's `git status --short`, then run each named test once without a mutation:
  each must pass, or stop and report that the worktree does not match; (3) run each mutation
  as `.claude/skills/mutation-spot-check/SKILL.md`, Running one, says, in the worktree only,
  never in the main tree; (4) report one line per mutation, `CAUGHT`, `SURVIVED` or `CAUGHT
  BY ANOTHER TEST`, with the failing test id and its failure line, and end with the three
  work-record lines `- backlog: <IDs>`, `- tasks: none` and `- findings: none` under `##
  Work record`. It may overlap the reviewers and the QA pass: it changes nothing in the
  main tree (`.gitignore` leaves the worktrees folder out). When it reports, remove the
  worktree and the branch the Agent tool's result names (`git worktree remove --force
  <path>`, then `git branch -D <branch>`): the copy keeps the tool from removing them. A
  surviving mutation is a `test-weakness` finding confirmed. (BUILD step 2's single
  mutation for a red check stays yours.)

Then triage every finding from every agent by the **findings policy** (`SKILL.md`), fix the auto-fix
ones (when a round has more than two auto-fix findings on files only you may edit, such as
skills, agent and command files and the team records agents read, start one `drafter` run
that returns each fix as its exact old and new text in its final report, Starting agents;
check each and apply it with the Edit tool; one or two you fix yourself), rerun the gates (the `fixes` task below does, when a fix changed code), and rerun only the reviewer whose finding changed code, once. Every
rerun reviewer, the prompt audit included, gets the review-diff command's diff since the
snapshot (the prompt audit: `since` that snapshot, with the same paths) and the list of
findings fixed, not the whole diff again (L-15), and is told to read no other diff file
(B-90). As you triage QA's report, give each new
open defect one field: `fixing: <change-name>` when this change fixes it, or while it waits
for the user under "Decisions for you"; `deferred: B-nn` when it is classed backlog, naming
a new backlog item that mentions the defect's ID. A dismissed defect becomes `wontfix` with
a `reason`. The defect log's check refuses an open defect with neither field, and an open
crash defect with only `fixing` still blocks archive. Give every new defect its `escaped`
field too, as the QA format says (map: QA format): the archived change whose G2 it got past,
or `none`; the KPIs count the escapes from it. The code reviewer's
rerun is told again whether an architecture review runs. When a fix changed code, run the `fixes`
task with the code review's snapshot and `--since <base>`: in one call it runs the gates, the
QA runner's pack (every scenario outside the slow set, and the slow set when the change selects
it; ADR-28) and its defect check, and writes the diff since that snapshot for the
code reviewer's rerun (the prompt audit's rerun still gets the review-diff command's `since` with
its own snapshot and paths). A failing QA pass shows `FAIL` but does not stop the task, so the
defect check and the diff still come. Report the QA results in G2: QA's run came before
the fixes (L-34). A second round of
new findings is triaged the same way, but only its minor findings are fixed before G2 (L-38),
with no third review: prove each test fix by the mutation its finding proposes, or one you
write, all in one mutation run as the Mutations bullet says. Its blocker and major findings are not fixed; they go under "Decisions for you" as
they are.

