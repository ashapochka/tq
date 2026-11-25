# Charters

Missions for exploration, and the corner-case classes to sweep. Each charter names an
area (a scenario tag) so `/qa` can pick the ones that cover what changed. A finding
becomes a scenario (if the behavior is right) or a defect (if it is not).

## Corner-case classes

- **Titles**: empty, whitespace only, one character, 10 000 characters, leading dash,
  shell metacharacters, quotes and apostrophes, Unicode (accents, CJK, emoji, right-to-left,
  combining marks), control characters, newlines through the `Title:` prompt, NUL.
- **Due times** (`add`, `when`): every documented form, case and spacing, midnight and
  noon, 24:00, leap day, 31 December to 1 January, the far future, daylight-saving gaps and
  overlaps in several zones, ambiguous numeric dates, a bare hour, past times, `+0m`.
- **Priorities**: every spelling and case, abbreviations, numbers out of range, repeated
  `-p`, `-p` in every position.
- **IDs** (`done`, `rm`, `restore`): `0`, negative, leading zeros, the `#` form quoted and
  not, repeated, huge (beyond 64 bits), thousands at once, a mix of valid and invalid, none.
- **State combinations**: done, removed, done then removed, restored, repeated commands,
  `done` on a removed task, `restore` on an active one, views after each.
- **Storage**: no data directory, read-only directory, corrupt file, empty file, a database
  from a newer version, an old version (v1, v2), left-over WAL files, a directory where the
  file should be, a path under `/mnt`.
- **Interruption and concurrency**: Ctrl-C, a killed process mid-command, many commands at
  once (add and add, add and done, done and done on the same ID), a command during a slow one.
- **Environment**: unset `HOME`, unset `XDG_DATA_HOME`, odd `TZ`, `LANG=C`, `TERM=dumb`,
  closed standard input, a closed or broken output pipe (`| head -1`), a narrow terminal.
- **Output**: alignment with long and wide titles, the year rule around the new year,
  overdue marking at the exact due second, empty views.

## Sessions (realistic use)

- **Morning triage** [add, list, done]: add a dozen tasks of mixed priority and due times,
  review the list, finish some, push others.
- **Weekly cleanup** [rm, restore, list]: review the done list, remove stale tasks, restore
  one by mistake and fix it.
- **Fat-finger day** [errors, args]: typos in commands, options and IDs; every error should
  be one clear line and change nothing.
- **Upgrade day** [upgrade, storage]: start from each older database version, use every
  command, then run an older command mix again.
- **Two terminals** [concurrency]: use `tq` from two shells at once for a while.
- **Travel** [due, list]: add tasks in one time zone, view them in another.
