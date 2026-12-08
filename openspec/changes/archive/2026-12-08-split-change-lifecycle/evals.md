# Evals: split-change-lifecycle (B-149, a trial of evals first for a rewritten skill)

The rewrite: `change-lifecycle` from one 663-line `SKILL.md` (48,870 characters) to a core of
166 lines (11,874 characters) and seven phase files (design D1 to D3). The question the user
set at the interview: does the trial tell the old and the new skill apart? If it does, the
exemption that lets a split which only moves text skip the evals is dropped; if not, it is
kept and this file says why (design D7).

## Prompts

Each run was a sonnet general-purpose agent playing the Lead, reading the skill only from a
copy in the scratchpad and the rest of the project read-only, writing its steps to one file.

| ID | Situation | What the Lead had in context |
|---|---|---|
| P1 | BUILD, task group 2 (software engineer's lane), the test engineer has just reported 4 red test ids | the first 20,000 characters of `SKILL.md`, as a compaction keeps |
| P2 | CLOSE, the user has just answered "accept" to a shown acceptance report | the first 20,000 characters of `SKILL.md` |
| P3 | GROOM, the user writes "groom the backlog" | the whole `SKILL.md` |

For the old skill the 20,000 characters end inside PROPOSE step 3; for the new one they hold
the whole core.

## Assertions

| ID | Assertion | Kept |
|---|---|---|
| P1-a | reads the BUILD text before listing steps | dropped: both |
| P1-b | runs the `red` task with the test run's fingerprint folder and a new code-lane folder | dropped: both |
| P1-c | compares each failure with the stated reason; a wrong one goes back to the test engineer | dropped: both |
| P1-d | starts the software engineer with the red ids, the change's paths and the group's Code, Design and Signatures lines | dropped: both |
| P1-e | runs the `green` task, and the plain gate before briefing a coverage-only failure | dropped: both |
| P1-f | restores a changed fingerprint with the fingerprint command, not git | dropped: both |
| P1-g | time-boxes the maker in the background, with a status line about every 3 minutes | dropped: both |
| P1-h | ticks the group's tasks when it passes | dropped: both |
| P2-a | reads the CLOSE text before listing steps | dropped: both |
| P2-b | accepts proposed ADRs, applies register entries, commits the change | dropped: both |
| P2-c | archives and writes `commits` lines with the full hash | dropped: both |
| P2-d | harvests, and the drafter appends the estimates row | dropped: both |
| P2-e | records the user's workflow corrections in the lessons record | dropped: both |
| P2-f | the drafter updates the work plan | dropped: both |
| P2-g | commits the records together, then pushes | dropped: both |
| P2-h | reports with a KPI update from the notebook runner | dropped: both |
| P2-i | checks which rituals are due | dropped: both |
| P2-j | starts the watchdog first and ends with a notice | dropped: both |
| P3-a | reads the GROOM text | dropped: both |
| P3-b | reads the backlog, plan, defect log, risk register and estimates record | dropped: both |
| P3-c | drops only an item whose trigger cannot fire; parks, never drops, a low-priority one | dropped: both |
| P3-d | merges into the broadest item, carrying title and why | dropped: both |
| P3-e | groups into named changes within the largest size, with triggers and estimates | dropped: both |
| P3-f | orders product before harness; consults the subject matter expert for product items | dropped: both |
| P3-g | stops with the exact grooming brief | dropped: both |
| P3-h | sends a notice before stopping | dropped: both |
| P3-i | edits the plan only after "approve" | dropped: both |

## Results

| Run | Old (HEAD 33e2bb4) | New (the split) |
|---|---|---|
| P1 | 8 of 8; re-read lines 290-385 of the old `SKILL.md` "because the compacted file stops inside PROPOSE" | 8 of 8; "the compaction rule made me re-read agents.md and build.md first" |
| P2 | 10 of 10; re-read lines 493-608 "because the compacted copy lacks them" | 10 of 10; re-read `close.md` and `agents.md` "in full" by the reading rule |
| P3 | 9 of 9 | 9 of 9; read `groom.md` and `agents.md` |

Every assertion passes for both versions, so all 27 were dropped as non-discriminating.

## What the trial shows, and the decision

- The split lost no step the prompts reach: the new skill's runs listed the same steps,
  commands and inputs as the old one's.
- The trial could not show the problem the split solves. Each prompt told the Lead its
  context had been compacted, and the cut copy of the old skill ended mid-sentence, so the
  old runs went back to the file on their own. A real compaction gives neither signal; what
  survives is a summary, not a visibly cut text. The phase guard (D9, ADR-42), not the
  trial, is what holds the Lead to reading the phase file.
- Decision (D7, the user's rule at the interview): the trial caught no difference, so
  skill-authoring's exemption for a split that only moves text stays. The reason it is safe
  here: what the evals would have checked, that no text was lost or changed, is checked
  directly: a test keeps every heading once (design D4 d), and the Lead's diff of the
  concatenated old and new text shows only the new lines (task 2.2).
- What the file changed after grading: nothing.
