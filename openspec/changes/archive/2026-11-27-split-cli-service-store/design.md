# Design

## Context

Measured on 2026-11-27 (commit dc73231): `cli/__init__.py` 200 lines, `service.py` 196,
`storage/task_store.py` 196, `storage/transitions.py` 128, `cli/exits.py` 61; every other
module is 147 or fewer. Each planned action (B-15 purge, B-16 reopen, B-07 watch) adds about
20 lines to each of the three. Most of `task_store.py` and `service.py` is docstring
contracts, which stay; the split makes room by job, not by trimming contracts.

Who uses the names that move (checked with grep):

- `tq.cli`: tests use only `cli.main`, `cli.run`, `cli.exits` and `cli.parsers`; the entry
  point is `tq.cli:run`. `tests/unit/cli/test_exits.py` patches `cli.exits.finish`, which
  stays where it is.
- `tq.service`: imported by `cli/__init__.py` and `tests/unit/test_service.py` (all three
  names). `tests/unit/test_architecture_rules.py` reads `src/tq/service.py` by path in two
  tests (no `sqlite3` or `os`; storage reached only through `TaskStore` and `database_path`).
- `TaskStore.complete/remove/restore`: called by `service.py` and 28 times in
  `tests/unit/storage/test_task_store_lifecycle.py`. `untranslated_store_methods` in
  `test_architecture_rules.py` checks that every public method of the class `TaskStore`
  is one failure-translation block.
- `qa/areas.json` maps `src/tq/service.py` to QA scenario tags.
- `scripts/arch_lib/source.py` reads layers by their first package part, so `tq.service.tasks`
  is still layer `service`; `tests/unit/test_architecture.py` treats a layer as a module or
  a package, so its layering rules cover the new files unchanged.

## Goals / Non-Goals

**Goals:**
- Each module does one job, and the three crowded areas start at about 70% of the limit or
  less, so the three planned actions fit without another split.
- Identical behavior, shown by the unchanged behavior and end-to-end suites.

**Non-Goals:**
- Any wording change, including the title-first hint in `check_due_text` (B-21, ADR-16).
- Moving `check_due_text` into `domain`: it still carries command-line wording, which
  ADR-16 rule 1 keeps out of `domain`; once B-21 moves that hint to `cli`, B-21 decides
  where the rest belongs.
- Merging the profile's Paths with `STRUCTURE.md` (B-40).
- Shortening docstring contracts, for example by naming one common base class for the
  storage failures. That would change how ADR-16 rule 3 is applied, so it is a decision of
  its own.

## Decisions

### Package tree after the change

Only the three areas change; layers and dependency rules (ADR-04) are as before.

```
src/tq/
  cli/                 PRESENTATION
    __init__.py          run(), main(), dispatch, the table of commands           ~95
    exits.py             exit codes (moved here), finish(): closed pipe -> 141     ~70
    parsers.py           (unchanged)                                               137
    capture.py           add and when: the title prompt, storing, previewing a due ~55
    listing.py           list                                                      ~35
    changes.py           done, rm, restore: one all-or-nothing step per command    ~65
  service/             APPLICATION
    __init__.py          package marker
    tasks.py             TaskService: one method per user action                   ~135
    due_text.py          check_due_text(): reads --due text, explains a likely slip ~50
    opening.py           open_task_service(): the service on the real database     ~30
  storage/             PERSISTENCE
    task_store.py        TaskStore: open (with schema), add, all_tasks, close,
                         and .changes                                              ~130
    task_changes.py      TaskChanges: complete, remove, restore, each translating
                         storage failures                                          ~105
    transitions.py       (unchanged: the SQL of the state changes)                  128
```

Imports stay one-way inside each layer: `cli/__init__` imports the handler modules; the
handler modules import `cli.exits`, `cli.parsers`, `render`, `service` and `domain`, never
the `cli` package root. `service.tasks` imports `service.due_text`; `service.opening`
imports `service.tasks` and storage. `storage.task_store` imports `storage.task_changes`,
which imports `transitions` and `failures`.

### `cli`: dispatch in the package root, handlers by job

`cli/__init__.py` keeps the docstring about exit codes, `run`, `main` and `_dispatch`, and
the table that maps each command name to its handler. The handlers become public functions
of their module, named after the command with a `_command` suffix (`add_command`,
`when_command`, `list_command`, `done_command`, `rm_command`, `restore_command`), so none
shadows a builtin. Their docstrings move with them. `_ask_for_title` goes with `add` to
`capture.py`; the shared `_change_tasks` goes to `changes.py`. Grouping follows the specs:
`capture.py` serves task-capture, task-priority and due-preview; `listing.py` task-list;
`changes.py` task-completion and task-removal. B-21's hints land in the handler they are
true for (ADR-16 rule 2); B-15 and B-16 go to `changes.py`; B-07's `watch` gets its own
module.

`EXIT_OK`, `EXIT_REFUSED`, `EXIT_USAGE` and `EXIT_INTERRUPTED` move to `cli/exits.py`
beside `EXIT_CLOSED_PIPE` and `EXIT_FAILED_OUTPUT`. That is the import B-17 named: without
it, a handler module would import the `cli` package root that imports it.

Alternative rejected: one `cli/commands.py` with all six handlers (about 115 lines). It
would reach the limit again after the three planned actions and B-21's hints.

### `service`: a package with one module per job

`service.py` becomes `service/` like `cli/` and `storage/` before it. `__init__.py` is a
package marker with the layer's docstring and re-exports nothing, as in `domain` and
`storage`: each caller imports from the module that holds the name, so the tree says where
each thing lives. `cli` modules import `TaskService` from `tq.service.tasks`,
`check_due_text` from `tq.service.due_text` and `open_task_service` from
`tq.service.opening`. `opening.py` is the only service module that imports storage's
`database_path`; `tasks.py` imports only `TaskStore` (for the constructor's type).

Alternative rejected: keep `service.py` with `TaskService` and move only the two functions
out. `open_task_service` cannot go to `cli` (ADR-04 forbids `cli` importing storage), and a
new top-level module for it would be a sixth layer.

### `storage`: state changes in their own class

`TaskStore` keeps one connection for its whole life and stays the only object the service
receives (ADR-04). In `__init__`, after the schema is ready, it creates
`self.changes = TaskChanges(self._connection, db_path)`. `TaskChanges` has `complete`,
`remove` and `restore` with the same signatures, contracts and docstrings as today's store
methods; each is one `with reported_as_tq_errors(...)` block around the `transitions`
function, as now. It does not open or close anything: its docstring says it is valid while
its store is open, and `TaskStore.close` still closes the connection. The service calls
`self._store.changes.complete(ids, now)`.

This is a plain class, not an abstraction: no base class, no `Protocol`. It holds the
connection the way `TaskStore` does, because the state changes need it and must not be
called on a closed or foreign connection.

Alternatives rejected:

- Move `add`'s insert into a module function and keep all methods on `TaskStore`: saves
  about 16 lines, so the next action fits but the one after does not.
- Two objects passed to `TaskService` (a store and a changes object): every one of the
  service's constructions in tests and `open_task_service` changes, and the service could
  be given a changes object on another database.
- A common base class for the five storage failures, so each `Raises:` section names one
  class instead of four: saves about 18 lines, but changes how ADR-16 rule 3 is applied
  ("the `Raises:` sections ... name these subclasses"); left for its own decision.

### Tests that follow the move

Only references to moved names change; no assertion changes.

- `tests/unit/test_service.py`: the import line, to the three new modules.
- `tests/unit/storage/test_task_store_lifecycle.py`: `store.complete(...)` and the like
  become `store.changes.complete(...)`.
- `tests/unit/test_architecture_rules.py`: the two service tests read every module under
  `src/tq/service/` instead of `service.py`, and keep their expectations (the union of
  storage names imported is still `TaskStore` and `database_path`).
  `untranslated_store_methods` also checks the public methods of `TaskChanges` in
  `storage/task_changes.py`, with a sample in its own unit test, so the translation rule
  keeps covering the state changes where they now live.

Corrected during review: the reviews added seven tests that close gaps at the new seams
(no existing assertion was weakened). `test_failures.py` gains a busy lock met by
`store.changes.complete`, which checks the path the store hands to `TaskChanges`. The service
boundary test compares per module (`opening.py`: `TaskStore` and `database_path`; `tasks.py`:
`TaskStore`; the others: nothing) instead of the union. New fitness tests, each with a sample
that shows it can fail: the layer markers of `domain`, `storage` and `service` re-export
nothing, and `TaskChanges.__init__` only keeps its arguments. `.claude/rules/storage.md` and
`.claude/rules/architecture.md` state the two rules.

### Test strategy per layer

- Unit: the tests above, plus the size test and the README tree test, which drive the
  change. The rest of the unit suite is the safety net and must pass unedited.
- Behavior (Gherkin, in-process through `cli.main`) and end-to-end (the installed `tq`):
  unchanged, and must pass unedited. They are the proof that nothing a user sees moved.
- Mutation checks by the Lead after the move, each restored: drop the failure translation
  in `TaskChanges.complete` (a failures test must fail); drop the connection close in
  `TaskStore.__init__`'s failure path (the leak test must fail); drop the prefix hint in
  `check_due_text` (a due-preview or capture test must fail); map `TqError` to exit 2 in
  `main` (an exit-code test must fail).

### Tools and gates

Unchanged, all must pass: ruff check and format (style and docstring presence on the
source), mypy strict on the source and scripts (the moved code type-checks as before),
pytest with 100% branch coverage of the source and scripts (moved code stays covered;
ADR-18), the traceability check and `openspec validate --all --strict`. No new dependency.

### README first

The Lead edits the README tree to the layout above before any code moves, so
`tests/unit/test_readme_tree.py` fails for the right reason (new files listed but missing,
`service.py` present but not listed) and passes only when the code matches.

## Risks / Trade-offs

- [A behavior dropped in the move, such as the close on a failed open or the failure
  translation] -> the unchanged suites, 100% branch coverage, and the four mutation checks.
- [A circular import in `cli`] -> the exit codes move first; the handler modules never
  import `tq.cli` itself; `main` and `run` are exercised by the behavior and e2e suites.
- [`store.changes` reads oddly or is used after `close`] -> it is documented as valid while
  its store is open, which is the rule for the store's own methods today; a use after close
  fails the same way as now (a closed connection).
- [An import path missed in a test, so it tests nothing] -> imports fail loudly; the test
  count before and after must match.
