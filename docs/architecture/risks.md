# Risk register

Risks that outlive the change that found them, rated as the `risk-assessment` skill
describes (ADR-21). The Lead adds and changes entries: from a change's design at PROPOSE,
and from an accepted architecture audit or review. Agents propose entries; they never
write this file. Newest last; an entry is closed, never deleted.

Each entry is `## RK-nn <title>` with the fields status (open, mitigating, accepted,
closed, realized), likelihood and impact (low, medium, high), since (`YYYY-MM-DD, <origin>`),
statement (`If <condition>, then <consequence> for <driver or user>.`), mitigation
(`avoid`, `reduce`, `transfer` or `accept`, a colon, the action), owner (a role), review
(the trigger to look again) and links (`QS-nn`, `ADR-nn`, `B-nn`, `H-nn`, or `none`).
`tests/unit/test_arch_docs.py` checks the format.

## RK-01 Start-up time is unmeasured while a prompt hook is planned
- status: open
- likelihood: medium
- impact: medium
- since: 2026-11-27, H-02
- statement: If modules are added to the start-up path while no one re-measures start-up, then a prompt hook built for B-07 misses QS-06's 50 ms for the user at every prompt.
- mitigation: reduce: run ADR-14's spike step 1 (installed command, 50 runs, median and p95) before deciding ADR-14, and record the figure in QS-06's measure
- owner: solution architect
- review: when B-07 or ADR-14 is taken up
- links: QS-06, ADR-01, ADR-14, B-07

## RK-02 Storage failures are recognized from SQLite's message text
- status: accepted
- likelihood: low
- impact: medium
- since: 2026-11-27, H-02
- statement: If a Python or SQLite upgrade changes the wording of a lock, read-only or not-a-database error, then the user gets a traceback instead of QS-02's one-line refusal.
- mitigation: accept: the real-lock and read-only tests fail on the new version before release; switch to error codes when the Python floor allows
- owner: solution architect
- review: when `requires-python` rises to 3.11 or later, or a failure test breaks after an upgrade
- links: QS-02, ADR-16, ADR-02
