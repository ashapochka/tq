# ADR-24 Purge erases tasks in the bin for good, after a question or --yes; IDs are never reused and rm still moves to the bin
- status: accepted
- date: 2026-11-29
- origin: reopen-and-purge
- supersedes: ADR-07

## Context

- ADR-07 says "Erasing for good, `purge`, is deliberately not built (B-15)". Its
  consequences name the cost:
  - "Nothing can be erased, including a task with something private in it";
  - "The bin grows without limit".
- The drivers already expect purge:
  - "the one irreversible command, `purge`, is deferred and would ask first" (drivers.md,
    Recoverable by default);
  - QS-07's measure: "the one irreversible command asks first".
- reopen-and-purge proposes `tq purge <ID>...` and `tq purge --all`:
  - purge shows the tasks and asks `[y/N]`, and `--yes` skips the question;
  - it refuses when there is no terminal to ask on;
  - it erases only tasks in the bin, and refuses a task restored while the question waits.
- IDs use `AUTOINCREMENT` (ADR-07). SQLite keeps the highest ID it has given out in its
  sequence table, so deleting rows, even the row with the highest ID, does not lower it.
- Each change runs in one explicit transaction (ADR-02). Commands that name several IDs
  are all or nothing (ADR-08). B-49 moves the state predicates into a pure domain module
  that storage calls inside its transaction.
- The standard streams stay with `cli` (ADR-22, rule 2). Hints that name a command line
  are added in `cli` (ADR-16).
- Hypothesis, not verified on this machine: with SQLite's `secure_delete` off, its usual
  build default, a deleted row's text stays in the database file's free pages until they
  are reused or vacuumed. Older page images also stay in the `-wal` file until the log is
  overwritten or reset.

## Decision

1. **IDs are never reused.** Task IDs use `AUTOINCREMENT`, so no ID is given twice. This
   holds for removed tasks and for erased ones, including the highest ID. (Kept from
   ADR-07.)
2. **`rm` moves tasks to the bin**, with no question:
   - it sets `removed_utc` and prints how to undo the move;
   - `restore` takes a task out of the bin;
   - the default list shows active tasks only.

   (Kept from ADR-07.)
3. **`purge` is the only command that deletes rows**, and it deletes only tasks that are in
   the bin. A task reaches purge through a reversible `rm` first. Nothing erases an active
   or done task directly.
4. **Purge asks first.** It shows the tasks as `list --bin` does and asks one question.
   Only `y` or `yes` erases. `--yes` skips the question. Without `--yes`, it refuses a
   standard input that is not a terminal: an answer from a pipe is not the user's
   agreement.
5. **The question comes before the write transaction, and the check runs again inside
   it.** The question never holds the write lock.
   - Inside one write transaction (ADR-02), storage calls the pure domain check "every task
     in the bin" (B-49) on the IDs it showed, then deletes them, all or nothing (ADR-08).
   - `--all` erases the set it showed, never tasks that reached the bin later.
6. **An erased task is absent.** No tombstone and no record of erased tasks is kept.
   Every command treats the ID as unknown.
7. **Layers.**
   - The answer, the terminal check and the `--yes` hint are in `cli` (ADR-22 rule 2,
     ADR-16).
   - The domain error for a task that is not in the bin names no command line; `cli` adds
     "remove it first with: tq rm <id>".
8. **Fitness test.** `tests/shared/unit/test_architecture_rules.py` asserts that a `DELETE`
   statement on the tasks table appears in exactly one storage module, the erasure module.
   It is tested against a sample that breaks the rule. The test cannot see SQL built at run
   time.
9. **A plain delete.** Purge deletes the rows and does nothing more to the file. An erased
   title can stay readable in the file's free pages and in the `-wal` file until SQLite
   reuses that space (RK-11, accepted). This was the user's choice at G1 of
   reopen-and-purge, of the three options the architect set out.

Out of reach: scrubbing deleted bytes from the file; emptying the bin on its own after a
while; undoing a purge.

## Options considered

| Question | Option | Why not |
|---|---|---|
| Erase at all | Keep the current choice: no purge (ADR-07) | Private text cannot be erased and the bin grows without limit (ADR-07 consequences); the user asked for purge (B-15) |
| How a task is erased | A tombstone: keep the row and blank it, with a third state | Adds a state against ADR-08's two timestamps, and every read must leave it out; its only gain, IDs kept without the sequence table, rule 1 already gives |
| What can be erased | Any task, not only tasks in the bin | One mistyped ID becomes unrecoverable, against QS-07; the bin is the staging step |
| What can be erased | Empty the bin by itself after a time | Erases with no question, against the drivers and QS-07 |
| Asking | No question, as `rm` does | The drivers and QS-07: the irreversible command asks first |
| Asking | Always require `--yes`, never ask | Erases with nothing shown first; a flag typed by habit protects less than a list and a question |
| Asking | Take the answer from standard input even when it is not a terminal | `yes \| tq purge --all` agrees with no human seeing the list; QS-04 refuses input that only looks like agreement |
| Where the question sits | Ask inside the write transaction | Holds the write lock while the user thinks; the other terminal's write fails after the busy timeout, against QS-02 |
| What `--all` erases | Whatever is in the bin at commit | Erases tasks the user never saw in the list |
| Bytes on disk | (b) Run purge with `PRAGMA secure_delete = ON`, with a test that the title's bytes are gone from the closed file | Recommended by the architect; the user chose the plain delete at G1 |
| Bytes on disk | (c) Option (b) plus a `wal_checkpoint(TRUNCATE)` after the transaction | Best effort only: a reader in another terminal can block the checkpoint (QS-02); the user chose the plain delete at G1 |

## Consequences

- Easier:
  - private text can leave tq, and the bin can be emptied;
  - the rule for what purge may erase is one pure domain function with its own unit tests
    (B-49).
- Harder:
  - some actions are now irreversible;
  - rule 1 now depends on SQLite's sequence table as well as on the column (RK-10);
  - an erased task's text can stay readable in the file for a while (RK-11, accepted);
  - the behavior tests need a standard input that looks like a terminal.
- Must change now:
  - ADR-07 becomes `superseded`, with `superseded-by: ADR-24`;
  - ADR-08's consequence "There is no command to reopen a done task (B-16)" is replaced;
  - drivers.md's "Recoverable by default" and QS-07's measure name `purge` and `undo`;
  - the index row and the README's command list;
  - the fitness test of rule 8.
- Deferred: an automatic bin limit, until the user asks for one.
