---
paths:
  - "src/tq/domain/due/**"
---

# Due-time parsing

- `parse_due(text, now, settings)` (ADR-09, ADR-22) is a pure function returning a UTC
  moment; the clock and the settings are always passed in, never read.
- Pipeline: normalize, offsets, dates, times, resolve (one module each).
- A date with no time defaults to `settings.default_due_time`
  (`tuning.default_due_time` in `src/tq/config.toml`, ADR-22). A time not in the future is refused.
- Numeric dates that do not start with a four-digit year (`3/4`, `25/11`, `11-25`) are refused, never guessed, even when only one order makes sense.
- A bare hour such as `9` is not a time. Only English day and month names.
- Days and weeks keep the clock time across daylight-saving changes.
- Errors carry the data for hints, for example the words swallowed into the due
  text when the title was put after `--due`. Command-specific hint text belongs in
  `cli`, built by `render` (ADR-16); a fitness test keeps commands and options out of
  the strings of `domain`, `service` and `storage`.
- Spaced am/pm (`5 pm`) is joined in `normalize`. Due times must be before 31 Dec 9999
  local time (`DueTooFarError`); a date that does not exist is a different error.
- The accepted forms are specified in `openspec/specs/due-expressions` and
  explained for users in the README: change them together.
