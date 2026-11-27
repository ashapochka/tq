# ADR-05 Specs are the contract; tests come first, in three layers
- status: superseded
- date: 2026-11-24
- origin: add-task-command
- superseded-by: ADR-18

## Context

Behavior should be defined once, where the user can read it, and the tests should
not drift from it.

## Decision

OpenSpec specs under `openspec/specs/` define the observable behavior; changes go
through propose, apply and archive. Every `#### Scenario:` has a Gherkin scenario
of the same name (`scripts/check_traceability.py` fails otherwise, and names are
unique project-wide). Work is contract-first and test-first: a test is seen failing
for the right reason before the code that passes it, and a scenario is never edited
to make a test pass. Three test layers: unit, behavior (Gherkin through pytest-bdd,
in-process with an injected clock) and end-to-end (the installed command as a
subprocess). Gates: ruff, mypy strict on `src/`, pytest with a 90% branch coverage
floor, the traceability check and `openspec validate --strict`.

## Options considered

No alternatives were recorded.

## Consequences

- `main(argv, stdin, now)` is the only test seam in production code; there is no
  flag or environment variable for faking time.
- A scenario that only says something is absent passes before the code exists, so
  it needs a positive line (`CLAUDE.md`).
- The end-to-end layer cannot control the clock of the real binary, so
  clock-dependent behavior is covered in the behavior layer.
