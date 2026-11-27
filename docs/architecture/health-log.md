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

## H-02 2026-11-27 | scope: full | commit: working-tree

Trial audit of add-architecture-method-skills, on the working tree over 25b66f9: the first
run with the method skills (evaluation, views, risk assessment) and the quality scenarios
QS-01 to QS-07. The agent ran on its default tier (opus / medium) with the definition
committed before the change, and read the skills because its prompt asked.

Snapshot (from `scripts/architecture_candidates.py`): 7 layer edges, all allowed;
0 modules near the size limit (was 3); 0 functions over 25 lines; 0 abstractions; 0
mutable values; 0 backend errors in contracts (was 5); 21 decisions (18 accepted, 2
proposed, 1 superseded) when the audit ran; 10 archives since the last audit.

Health: layering healthy (stable); module and function size healthy (improved from act);
abstraction discipline healthy (stable); error and boundary contracts watch (improved from
act); decision-log currency watch (stable); rules a test could check watch (improved);
dependency footprint healthy (stable).

Evaluation: all seven quality scenarios evaluated; sensitivity points S-1 to S-4;
trade-offs T-1 (busy timeout: QS-02 against QS-06) and T-2 (the size limit: QS-03's measure
against its response); risks AR-1 to AR-4; non-risks N-1 to N-5; risk themes "driver
records ahead of the product" and "runtime measures nobody re-measures".

Findings and what came of each:
1. stale-decision (major): QS-07 claimed a one-command undo for `done`. Fixed in the change
   (narrowed to removing a task; completing waits for B-16).
2. stale-decision (minor): B-21's planned fitness test would fail on code ADR-16 allows.
   B-21's text corrected.
3. fitness-gap (minor): layer tests list forbidden imports, not allowed edges. B-48.
4. cohesion-coupling (minor): the bin rule lives in storage. B-49.
5. stale-decision (minor): ADR-10's wording for a relative `XDG_DATA_HOME`. B-50.
6. structural-risk (minor): start-up unmeasured while a prompt hook is planned. RK-01.
7. structural-risk (minor): failures recognized from message text. RK-02.
