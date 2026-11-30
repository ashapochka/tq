# ADR-09 Due-time parsing is a pure function with an injected clock
- status: accepted
- date: 2026-11-24
- origin: add-task-command, flexible-due-input

## Context

Users type due times in many forms, and the answer must not depend on the machine
or guess at ambiguity.

## Decision

`parse_due(text, now)` is a pure function that returns a UTC moment; the clock is
always passed in and never read. It is a small hand-written grammar split by job
(normalize, offsets, dates, times, resolve). A date with no time defaults to 09:00,
a time that is not in the future is refused, and ambiguous numeric dates such as
`3/4` or `11-25` are refused instead of guessed. Only English day and month names
are understood.

## Options considered

| Option | Why not |
|---|---|
| A date-parsing library such as `dateparser` | Slow to import, large, and resolves ambiguity by guessing |

## Consequences

- Behavior is identical on every machine and can be tested with a fixed `now`.
- Import cost grew from about 14 ms to about 21 ms with the larger package
  (flexible-due-input).
- Some natural forms are refused, for example `5 pm` with a space (B-21).
- 2026-11-27: the 09:00 default is a configured value (`src/tq/config.toml`), passed in
  with the settings like `now`, never read by the domain (ADR-22).
- 2026-11-29: `tq watch` reads the clock at each check. `watch_command` builds the real
  clock and sleep and passes them to `run_watch`, so the parser and the claim still get
  `now` as an argument (ADR-14 rule 7).
