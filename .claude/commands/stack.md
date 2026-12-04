---
description: Compare technologies for a question against the project's drivers, with the stack-evaluator agent
argument-hint: <question, for example how tq should send terminal notifications from WSL>
allowed-tools: Bash(uv run pytest tests/records/unit/test_arch_docs.py) Read Grep Glob
---

Evaluate a technology question: `$ARGUMENTS`. If it is empty, ask what to evaluate and stop.

1. Restate the question in one sentence and list the drivers from `docs/architecture/drivers.md`
   that matter for it. If the question assumes a preferred answer, remove the preference.
2. Start the `stack-evaluator` agent (run description `[<change-name>] stack`, or `[adhoc]`) with the question, those drivers and the backlog line (`Backlog items this run serves: <IDs>`, see `change-lifecycle`, Starting agents; `none` without a change) only. Do not give it your
   opinions, a preferred option or this conversation, and do not add project or personal details.
3. Show the agent's report as it is, then add one line with its recommendation and confidence.
4. Outside a change, apply nothing; inside one, the Lead triages by the `change-lifecycle`
   skill (ADR-15). If the user accepts the proposed record, write it to
   `docs/architecture/decisions/NN-slug.md` with the status they choose (`accepted`, or
   `proposed` while a spike runs) and add its row to the index in
   `docs/architecture/README.md`; `uv run pytest tests/records/unit/test_arch_docs.py` checks both. If they
   decline, nothing is written; a deferred question becomes a `BACKLOG.md` item (kind `decision`,
   with a trigger), and its ID is reported.
