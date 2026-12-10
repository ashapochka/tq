# Change lifecycle: CLOSE

Part of the `change-lifecycle` skill; read it when its Phase files table says (`SKILL.md`).
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

## 5. CLOSE (on "accept")

"Accept" counts only as the answer to an acceptance report that was shown. In a picked run
the Lead's acceptance takes its place: the report's last line `Accepted by the Lead under
L-73.` (The picked run, below). Then, without a further request:

1. Set every `proposed` ADR of this change to `accepted` (file and index), write each
   accepted register entry to the risk register (map: risk register) and apply each accepted
   change to an existing one, as the architect command says, and commit the change.
2. Archive it (the archive guidance in the OpenSpec configuration (map: OpenSpec configuration)
   applies). Every item the
   change closes gets a `commits` line with the full 40-character hash of the commit from
   step 1, preceded by any earlier commit of this change's work (made on the user's
   request before CLOSE): each backlog item moved to Done, each defect it fixed, each
   register entry it closed (map: backlog, defect log, risk register) (L-30). A fixed defect QA has not verified also
   gets `deferred: B-nn`, naming a new backlog item that mentions the defect, triggered by the next QA run. One `drafter` run does this step's backlog part and steps 3 and 5 together;
   start it only after you have archived (this step), harvested and written the code
   metrics rows (step 3), and decided step 5's placements and revised estimates. It writes the `commits` lines in the backlog
   from the hash you give it; the defect log's and the risk register's `commits` lines
   stay with you (outside its lane).
3. Harvest with the agent costs script (profile: Scripts), and have the `drafter` append
   the change's row to the estimates record (map: estimates record), with its Kind: read
   it from the change's plan row before step 5 moves a finished wave to the Done table
   (which has no Kind column), or, for a change without a plan row (a fast-lane fix), set
   it by `effort-estimation`'s rule, and give it in the drafter's brief. Write the change's
   code metrics rows yourself, after the archive: the code metrics command (profile:
   Scripts) with `record --change <change-name>`. When it refuses about the coverage data
   (no coverage data, data older than a file, or partial data; its message says so), run
   the gate command (plain, profile: Scripts) and run it again; never give `--no-coverage`
   at CLOSE. Give the user its printed comparison, unchanged, in a code block in the CLOSE
   report.
4. Record in the lessons record every workflow correction the user gave during this change
   that is not there yet (ADR-20), with its rule placed as Starting a change says (ADR-30).
   Audit each skill this edits as Starting a change says (ADR-30 rule 4).
5. Have the `drafter` update the work plan (map: work plan) (L-32) from the placements and
   revised estimates you decide: mark this change done with its commit,
   mark `next` the first row not done in the plan's order (a row put back to `planned` at
   INTAKE comes before the rows after this change), and place every backlog item the change added in the
   row it belongs to, or under "Not yet placed"; a row that gains an item gets its
   estimate revised (L-39); carry in what this session's waits found about later rows
   (Starting agents, L-54). The same run keeps both files readable at a glance (L-48,
   L-67): when this change's row was the last of its wave not done, it moves the wave's
   rows to the plan's Done table and deletes the wave's section; it trims "Changes to
   this plan" to the latest day's entries (git keeps the older ones); and it keeps the
   backlog's open items in the plan's order, the planned ones wave by wave and row by
   row, then the parked ones, then those not yet placed.
6. Commit the archive, the ledger, the work records, the code metrics record
   (map: code metrics record), the estimates record, the lessons
   record with any skill step 4 edited, the work plan and the `commits` lines of step 2 (backlog, defect log, risk
   register) together.

Then push, as Starting a change says (L-64); in a picked run, only when its interview said
so (The picked run, below). Report the CLOSE to the user, and end that
report with a KPI update (L-68): run the notebook runner (profile: Scripts) with `--out` a
scratchpad folder, and give the KPI section's newest-window line, each KPI not met with
one line of cause, and any KPI whose newest window is on the other side of its target
from the window before it in the same table. Then check which rituals are due (Rituals)
and run them; a picked run holds them as The picked run says.

**The picked run.** In a run of several changes the user picked (Choosing what to
start, in INTAKE and PROPOSE's file, Phase files), push only when the run's interview said so (its answers are in the
change's design, "Interview"), check its spending cap, and hold every ritual but keeping
the work plan until the run's last CLOSE, as that section says; then start the run's next
change.

