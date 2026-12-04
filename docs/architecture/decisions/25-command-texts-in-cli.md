# ADR-25 A command's own parser and texts may live in its `cli` module; texts shared by several commands stay in `render`
- status: accepted
- date: 2026-11-29
- origin: reopen-and-purge

## Context

- ADR-16 rule 2: a hint that depends on the command is added in `cli`, and "the hint text
  is built by a pure function in `render`".
- Every module stays at 200 lines or less (drivers.md, Constraints). At reopen-and-purge
  `render.py` reached 198 lines and `cli/parsers.py` 195.
- reopen-and-purge put purge's parser, its question, its `erased` line, its not-in-bin
  refusal and its two error texts in the new `cli/purge.py`. The architecture review
  (F-01) found this breaks ADR-16 rule 2. It also leaves two homes for one job with no
  rule saying which a new text belongs in.

## Decision

1. A parser, a text builder or a text constant that only one command uses may live in that
   command's `cli` module. It stays a pure function or a constant: it returns text and never
   prints.
2. A text that two or more commands use stays in the `render` package (`render.py` until
   polish-cli-wording).
3. ADR-16 rule 2's "built by a pure function in `render`" becomes "built by a pure function
   in `render`, or in the command's own `cli` module under rule 1".

## Options considered

| Option | Why not |
|---|---|
| Keep ADR-16 as written and move every purge text into `render` | `render.py` has no room; it would have to be split by job first, a larger change |
| Split `render.py` and `cli/parsers.py` now | Larger than this change needs; the split is planned (RK-12) before the next wording change |
| The architect's draft, whose rule 2 also kept every hint that pairs with an existing one in `render` | `format_task_not_in_bin` pairs with `format_task_in_bin` but only purge uses it, and moving it needs the split first; the user accepted the Lead's narrower rule 2 at G2 |

## Consequences

- `cli/purge.py` conforms as built: `purge_parser`, `format_purge_question`,
  `format_erased`, `format_task_not_in_bin`, `NOTHING_ERASED` and `NO_TERMINAL` are used by
  purge alone.
- A text moves to `render` when a second command starts using it.
- `.claude/rules/architecture.md`'s `render` line names the exception.
- RK-12 stays open: `render.py` and `cli/parsers.py` still have no room. It is to be split
  by job before polish-cli-wording.
- 2026-12-01, polish-cli-wording: `render.py` became the package `render/` (`table`,
  `results`, `hints`), and the parsers of add and when moved from `cli/parsers.py` to
  `cli/capture_parsers.py`. Rule 2 now reads "stays in the `render` package"; RK-12 closes
  with that change. `tests/shared/unit/test_architecture_rules.py` checks rule 2's other side: a
  command's `cli` module never imports another command's module.
