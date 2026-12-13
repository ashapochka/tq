# Change lifecycle: GROOM

Part of the `change-lifecycle` skill; read it when a grooming is due or asked for.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

## 7. GROOM: the backlog grooming

Keeps the backlog short and the work plan true (L-33). The order of work is the user's
(roster: "Intent, priority, scope"), so a grooming ends with a plan brief the user
answers. Read the records named below, not the code.

1. Read the backlog's open items, the work plan, the open and deferred defects of the
   defect log, the open entries of the risk register and the estimates record (map: backlog, work plan, defect log, risk register, estimates record).
2. **Drop** only an item whose trigger can no longer fire, or never fired over many archives
   while a gate already catches what it feared: `closed: dropped: <reason>; no work in
   this repository`. An item that later work already settled closes with the commits
   that did it (L-30). An item that is real but low in priority is never dropped: it is
   parked, with when it comes back (L-49).
3. **Merge** items that one change would do together into the broadest of them: carry each
   merged item's title and why into it (`merged from B-nn (<title>): ...`) and close the
   merged one as `closed: dropped: merged into B-nn at grooming; no work in this
   repository`.
4. **Group** the remaining items into planned changes, each one OpenSpec change no larger
   than the largest in the estimates record (map: estimates record), unless the user asks to fold a
   wave's dependent changes into one (L-50, trial), and name each change; a change name never
   ends in `-r` and a number, the suffix of a second spec-review report of a day (`/spec-review`,
   step 4). Set
   each item's trigger to name its change (`the change <name> (wave <n> of the grooming
   plan of <date>)`), keeping an earlier condition as `..., whichever comes first`.
   An item that waits on something outside the plan is parked, with when it comes back.
   Estimate every open item and every planned change (`effort-estimation`, L-39): set or
   revise each item's `estimate` line.
5. **Order** the changes in waves. Put the product's changes before the harness's, and keep
   harness work within a budget; prefer deleting a harness part to adding one (L-46). A backlog item whose text names a
   `security blocker` (`team-retro`, step 7) is placed first in the plan, ahead of
   every other planned row, whatever its wave. When
   the plan places items for product changes (section 1, step 2), start the
   `subject-matter-expert` in mode `consult` with each item's ID, title and why, as the
   backlog states them, before the brief: carry what
   it finds about an item's value or scope into the item's estimate or the brief's
   Questions. Stop with the plan brief:

```
## Grooming: <date>
Dropped: <B-nn: one-line reason> each, or "None"
Merged: <B-nn, B-nn into B-nn> each, or "None"
Plan: <wave n: change (items): size, $low-high, low-high min> one line each, in order; then
      a total of the planned changes' ranges; then "Parked: <B-nn: until ...>"
Questions: <each: its subject in one line (Starting a change, Asking the user), then
           "I recommend ... because ...", or "None"; after a retro, the `/skill-doctor`
           request (`team-retro`, step 5) may stand as a question of its own>
Reply "approve", or say what to change.
```

6. On "approve": rewrite the work plan (the open waves, rows with their status,
   estimate and kind, every finished wave's rows in the Done table, Parked, an empty
   "Not yet placed", "Last updated", and a "Changes to this plan" line with each reason
   the user gave), point every defect deferred to a merged item at the item that absorbed
   it, put the backlog's open items in the new plan's order (as CLOSE step 5 says), run
   the gate command (profile: Scripts) and read its own exit status, never one
   hidden behind a pipe, then commit the backlog, the work plan and the defect log (after a
   retro, also the retro log, `team-retro`, step 5) together, and push as Starting a
   change says (L-64). Keep the plan readable in a minute: a short summary first, the open work in
   order, and only the latest day's entries under "Changes to this plan" (L-48, L-67).
