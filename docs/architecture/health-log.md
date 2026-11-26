# Health log

One entry per architecture audit, newest last. An entry has the heading
`## H-nn YYYY-MM-DD | scope: full | commit: <short sha>`, a snapshot of the
numbers printed by `scripts/architecture_candidates.py`, and the findings with
what came of each (a backlog ID, a change name, or "declined"). The main session
appends it after you accept an audit; the architect agent never writes files.

## H-01 2026-11-26 | scope: full | commit: working-tree

First audit, run on the whole application. The real `solution-architect` agent gave
the findings below; a general-purpose stand-in run earlier (no Grep or Glob, most
ADRs unread) found the first three. Each finding was checked by hand against the code
and tests, and all seven hold; one overreach: finding 1 counts D-01 (an ID beyond 64
bits) as the same cause, but that needs an ID-size check in the domain.

Snapshot (from `scripts/architecture_candidates.py`): 7 layer edges, all allowed;
3 modules near the size limit (`cli/__init__.py` 197 of 200, `service.py` 183,
`storage/task_store.py` 171); 0 functions over 25 lines; 0 abstractions; 0 mutable
domain dataclasses; 5 `sqlite3` exception names in documented contracts; 13 decisions,
all accepted; 12 archives, never audited before.

Health: layering healthy; module size act; abstraction discipline healthy; error and
boundary contracts act; decision-log currency watch; rules a test could check watch;
dependency footprint healthy.

Findings and what came of them:

1. layer-leak (high): storage's contracts name `sqlite3` errors and `OSError`, `cli`
   may not import `sqlite3`, so a locked database ends in a traceback (reproduced with
   a lock held past the 5-second timeout). Recorded in B-18, which first needs an ADR
   that storage translates its failures into a `TqError` subclass.
2. structural-risk (high): three modules near the limit. B-23.
3. cohesion-coupling (medium): `service.py` has three jobs. B-23.
4. fitness-gap (high): nothing stops `service` importing `sqlite3` or `os`. B-22.
5. fitness-gap (medium): four more rules are untested (printing, clock reads, additive
   migrations, frozen values). B-22.
6. undocumented-decision (medium): where error wording lives. B-24.
7. stale-decision (low): README prose and the `errors.py` line. B-25.
