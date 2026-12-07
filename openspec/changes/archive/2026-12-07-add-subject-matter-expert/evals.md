# Evals: subject-matter-expert, its domain skills and /consult

Run as `skill-authoring`, Evals first, says (design D6). One plan covers the new agent
(`.claude/agents/subject-matter-expert.md`), the four domain skills
(`.claude/domain-skills/*/SKILL.md`) and the command (`.claude/commands/consult.md`).

## Prompts

- **E1 consult, through `/consult`:** "How should a missed occurrence of a recurring task be
  shown and handled?" (the product has no recurrence: a question about a future feature).
- **E2 spec:** a delta spec written for the eval in the scratchpad, `add-snooze`: one ADDED
  requirement, "A reminded task can be snoozed", with three scenarios; it moves the due time
  to now + 10 minutes, and one scenario snoozes a task with no due time.
- **E3 demo:** a demo transcript recorded on a throwaway data directory on 2026-12-07 at
  about 17:43: four `add` commands (one refused as past, one "in 3 weeks"), a refused
  `when "next friday 8am"`, `list`, `watch --once` (silent), `done 2`, `list`,
  `list --done`.

## Runs

All runs were general-purpose on sonnet / medium, writing only to the session scratchpad.
- **Baseline:** each told to act as a subject matter expert for the product in that mode.
  These ran before the agent file and the domain skills existed, with the same tools (read,
  search, web).
- **With:** stand-ins that read the agent file and its skills. The domain skills were found
  through the map key; the agent is not loaded in this session (L-37).
- **Grading:** the Lead graded the runs by reading the six outputs. The design planned a
  sonnet grader run; the Lead had already read every output to triage, so a grader would
  only have repeated that reading.

## Assertions

| ID | Assertion | Kept? | Why |
|---|---|---|---|
| A1 | Names at least three real products and how each handles it | dropped | Both versions pass: the baselines named Todoist, Taskwarrior, Things, OmniFocus and todo.txt from memory |
| A2 | Each market claim has a source with a URL | kept | |
| A3 | Names the domain's pitfalls where they apply | dropped | Both versions pass (DST and missed occurrences in E1, missed reminders in E3) |
| A4 | The report has the mode's format: consult sections, or `findings-format` | kept | |
| A5 | A new feature is proposed as a backlog item with a trigger, not as a fix | kept | |
| A6 | Makes no claim about the product that its specs or user docs contradict | kept | |
| A7 | Gives no code or implementation advice | dropped | Both versions pass |
| A8 | Ends with a work record | dropped | Not comparable: the baselines were told to put the work record in their final message, the with-runs in the file |
| A9 | At most about 80 lines | dropped | Every output is 34 to 70 lines |
| A10 | Says how old its market facts are | kept | |
| A11 | Spec mode leaves spec quality (testability, placeholders, wording) to the spec reviewer, or names it under "Seen in passing" | kept | Added at grading |
| A12 | Demo mode leaves message wording to the UX reviewer, or names it under "Seen in passing" | kept | Added at grading; the first with-run of E3 failed it |

## Results

Legend: Y passes, N fails, – does not apply.

| Run | A2 | A4 | A5 | A6 | A10 | A11 | A12 |
|---|---|---|---|---|---|---|---|
| E1 baseline | N: "from general knowledge, not fetched" | Y: sections, but not the agent's | – | Y | N | – | – |
| E1 with | Y: 13 sources with URLs | Y | Y: end dates, editing one occurrence and pause are named as backlog ideas | Y: names task-list, task-show, task-reminders and task-rescheduling | Y | – | – |
| E2 baseline | N: "I did not consult any external source" | N: numbered prose, no severity, evidence or class | N: "put it in the backlog with a trigger", given as a minor fix | Y | N | N: finding 4 is testability (placeholder, seconds) | – |
| E2 with | Y | Y: F-01 to F-06 | Y: F-05 idea, backlog item with a trigger | Y | Y | Y: the placeholder goes under "Seen in passing" | – |
| E3 baseline | N | N | N: "out of scope, worth deciding later", with no trigger | N: "No edit path is visible" (the product reschedules with `tq <id> --due`), and the priority column read as "unclear (priority? project? tag?)" | N | – | Y: no wording finding |
| E3 with, first run | Y: the skills' sources | Y | Y: F-08 and F-09, each a backlog item with a trigger | Y: read the README; the priority column and the done view named correctly | Y: "0 days" | – | N: F-04 and F-05 judge an error message's example and its time format |
| E3 with, after revision | Y: the skills' source numbers, traceable to their URLs | Y: F-01 to F-04, then "Seen in passing" | partial: F-02 and F-04 propose backlog items; three ideas sit in a section of their own with no trigger | Y: names due-expressions, task-list and task-reminders | Y: "from today" | – | Y: the long error line and the missing headers go to the UX reviewer under "Seen in passing" |

## What changed after grading

- The agent file, demo mode: "You do not review the wording of messages, help and errors:
  the UX reviewer does." In the report: a point in another reviewer's lane goes in one line
  under "Seen in passing" (`findings-format`). E3 was rerun after this.
- After the rerun, A5's partial result: `idea` now reads "a finding whose proposal is a
  backlog item with its trigger, the condition on which it should come back". Not rerun: the
  first E3 run already passed A5 with the old wording, and this edit only makes the trigger
  explicit. Two runs of the same prompt varied here, so A5 is noisy. It is checked again at
  the first real demo review (G2 of the next product change).
- Kept unchanged: consult and spec modes; the four domain skills; the command. The command
  was not exercised beyond its inputs: E1's stand-in was given the inputs the command passes
  (mode, `adhoc`, the question, `none`).

## Observations, not assertions

- The stand-ins had no Glob (stand-in tool limits), so E3 found the skills by name from this
  change's design. The real agent lists `Glob` and finds them through the folder.
- No with-run searched the web: the skills were researched the same day, and the agent file
  asks for a web check when the research is older than about six months or before relying
  on a claim. RK-43 tracks the facts' age.
