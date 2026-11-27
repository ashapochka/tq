---
name: work-record
description: The three-line record every agent ends its final report with, so the team's records can show what each run did per backlog item. Use at the end of every agent run.
---

# Work record

End your final report with this block. It comes after every other section, "Seen in
passing" included: nothing after it, not even a closing sentence. A script reads it, so
write it exactly in this form, as plain text (the block below is fenced only to show it):

```
## Work record
- backlog: B-19, B-31
- tasks: 2.1, 2.2
- findings: F-01 major, F-02 minor
```

- `backlog`: the backlog item IDs the Lead gave you for this run, copied as given. Do
  not choose or add items yourself. `none` if you were given none.
- `tasks`: the IDs of the change's tasks you worked on, as numbered in its task list.
  `none` when your prompt names no task group or task (a review, an audit, a fix for a
  finding).
- `findings`: every finding you raised in this report, each as its ID, one space and its
  severity: `blocker`, `major` or `minor` (`findings-format`; a QA defect uses its mapped
  severity). No colon, brackets or confidence. Disputes and doubts count as findings. A
  QA defect counts when it is new or regressed, not when it is verified; observations
  are not findings. `none` if you raised none.

Rules:

- The heading line is exactly `## Work record`. The three lines follow it directly, in
  the order shown, each starting with `- ` and with no bold.
- Lists are separated by commas. An empty value is `none`, in lower case.
- Leave out the files you wrote: they are read from your tool calls, not from the record.
- The record reports, it does not argue: put explanations in the report above it.
