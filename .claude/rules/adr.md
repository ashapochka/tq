---
paths:
  - "docs/architecture/**"
---

# Architecture decision records

- One file per decision: `decisions/NN-slug.md`, two-digit number, never reused.
  Fields in this order: `status` (proposed, accepted, superseded, rejected),
  `date`, `origin` (an archived change name, or `initial exploration`), and
  `supersedes` or `superseded-by` when a decision is replaced. Sections:
  Context, Decision, Options considered, Consequences.
- Options considered is a table of the alternatives that were actually weighed and
  why not. Where none were recorded write `No alternatives were recorded.`; never
  invent history.
- A decision is superseded, never rewritten into its opposite: write the new
  record, set `supersedes` on it and `superseded-by` plus status `superseded` on
  the old one.
- An ADR holds why. A rule in `.claude/rules/` holds what to do now and cites its
  decision as `(ADR-nn)`. A change's `design.md` holds that change's choices; one
  that outlives the change is promoted to an ADR at archive.
- Keep the index table in `docs/architecture/README.md` equal to the files; the
  unit test `tests/records/unit/test_arch_docs.py` fails when it drifts, and
  `tests/shared/unit/test_arch_docs_shared.py` when an `ADR-nn` mention names no record.
- Only the main session writes these files. The agents propose. A record drafted
  inside a change is written `proposed` and becomes `accepted` only by the user's
  answer at a gate (ADR-15).
