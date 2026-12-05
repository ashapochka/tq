---
name: docs-sync
description: What a change must update besides code - user docs, the package tree, rules, decisions, backlog and the defect log. Use before declaring a change done and when reviewing one.
---

# Keeping docs in sync

A change is not done while a document describes the old behavior or structure. Before
the acceptance report, check each of these against the diff:

- **User docs** (map: user docs and package tree): every command, option, message or limit a user can
  meet. Examples must run as shown.
- **Package tree** in the user docs: every module added, moved or removed, with its job
  in one line. A test may check the file list; the job line is yours to keep true.
- **Conventions** (map: conventions): a rule the change makes false is reworded in the
  same change, citing its decision.
- **Decisions**: a choice that outlives the change becomes a proposed record, and the
  index lists it.
- **Backlog**: items the change completes move to Done; debts it creates are added with
  a trigger; an item it moves keeps its history.
- **Defect log**: fixes are recorded with the change that made them; verified ones by QA.
- **The change itself**: design and tasks describe what was built, not what was planned.
  Correct them, and say "corrected during apply" where they changed.

When you make the change, report what you updated, and anything you left for the user
with its reason. When you review it, report each missing update as a finding.
