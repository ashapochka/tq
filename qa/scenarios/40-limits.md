# Limits and closed pipes

Scenarios the runner could not express until `<RANGE:a-b>`, `@stdout-closed` and
`[exit any]` existed.

## QA-046 A very long list of IDs gives a clean error, not a traceback [errors, done]
- origin: D-07 (a manual pass on 2026-11-25, reproduced by the main session)
@known D-07
$ tq done <RANGE:1-40000>
! tq: <ANY>
[exit 1]

## QA-047 A closed output pipe is not an error [errors, list]
- origin: D-08 (a manual pass on 2026-11-25, reproduced by the main session)
@known D-08
$ tq add buy milk
added #1  buy milk
@stdout-closed
$ tq list
[exit any]
