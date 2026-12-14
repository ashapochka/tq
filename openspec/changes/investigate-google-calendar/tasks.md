# Tasks

Backlog items: every group serves B-166. Group 1 is built by the test engineer and the
devops engineer (design D6, from the security review's F-03); the Lead does every other
task. No product code or spec changes.

## 1. Google's secret shapes in the gates (devops engineer; before the spike)

Tests: `tests/shared/unit/test_no_secrets.py`, `tests/tooling/unit/test_secret_scan.py`
Reuse: the helpers and fixtures `tests/tooling/unit/test_secret_scan.py` and
`tests/shared/unit/test_no_secrets.py` already use (`_samples()` builds every sample at run
time)
Design: D6, D4
Signatures: none new; `GOOGLE_CLIENT_SECRET` and `GOOGLE_REFRESH_TOKEN` are module constants
of the test file; the gitleaks config text is written by `run_gitleaks(command, folder,
prefix)` as today
Run: `uv run pytest tests/shared/unit/test_no_secrets.py tests/tooling/unit/test_secret_scan.py -q --tb=line -rf`
Code: `scripts/secret_scan.py`

- [x] 1.1 The test engineer adds D6's two shapes and their run-time samples to
  `test_no_secrets.py` (it passes in the test lane: name it with `--passing` at the red
  check), and the tests of D6 in `test_secret_scan.py`: the written config holds
  `useDefault = true` and the rules `google-oauth-client-secret` and
  `google-refresh-token`; a bare fake client secret, a bare fake refresh token and a
  console-shaped JSON file each report a leak with the matching rule ID.
- [x] 1.2 The devops engineer makes `scripts/secret_scan.py` write D6's config exactly,
  keeping gitleaks' default rules. Makes 1.1's tests pass.
- [x] 1.3 The Lead adds `client_secret*.json` and `google-calendar.json` to `.gitignore`.
- [x] 1.4 After the spike (which confirmed only the `1//` prefix): the refresh-token shape
  widened to `\b1//[A-Za-z0-9_-]{40,}` in both gates (D6). The test engineer changes the
  shape, its near-miss row (a value one character short under the widened shape) and
  the expected config, and adds a sample whose character after `1//` is not `0`; the devops
  engineer makes `scripts/secret_scan.py` write the widened rule.

## 2. The spike (Lead, with the user)

Tests: none (a throwaway script outside the repository; its results are records). Design: D2.

- [x] 2.1 Write the spike script in the session scratchpad as design D2 says (standard
  library only, never committed, no tq database, results to one file from an allow-list,
  never printing a secret).
- [x] 2.2 The user's console setup (D2, step 1), with what they saw: the scope's category,
  any billing prompt, whether "Publish app" is possible, and the unverified-app screen.
- [x] 2.3 The user runs the spike's steps (D2, step 2) in their own WSL terminal; the Lead
  reads only the results file, records the results under "Spike results" in the design,
  and confirms the test calendar is deleted, the token revoked (its status code) and both
  credential files deleted.

## 3. Records (Lead)

Tests: `tests/records/unit/test_arch_docs.py`, `tests/records/unit/test_backlog.py`,
`tests/records/unit/test_plan.py`, `tests/shared/unit/test_arch_docs_shared.py` (every task
of this group keeps them passing). Design: D1, D3, D4.

- [x] 3.1 ADR-47 and its index row (D3), status `proposed`, with the security review's
  F-02 and F-05 to F-08 in its rules and Must change list (D1).
- [x] 3.2 `docs/architecture/drivers.md` (D3).
- [x] 3.3 RK-21's mitigation line naming ADR-47, and ADR-47 added to the links of RK-54,
  RK-55 and RK-56 (written at PROPOSE, before the record existed).
- [x] 3.4 B-215 rewritten and re-estimated with its plan row, and the three new backlog
  items under "Not yet placed". Makes `uv run pytest tests/records/unit/test_arch_docs.py
  tests/records/unit/test_backlog.py tests/records/unit/test_plan.py -q --tb=line -rf` pass
  with them. Run: that line, then `uv run python scripts/run_gates.py`.

## 4. Integration checks (Lead)

- [x] 4.1 `scripts/architecture_candidates.py` (through the `verify` task), and `/architect
  review investigate-google-calendar` if it prints a TRIGGER; its report.
- [x] 4.2 Probe P1b (D5) and its result.
- [x] 4.3 The `code-reviewer` pass on the change's diff, built as the lifecycle says, and the
  triaged findings.
- [x] 4.4 `/qa investigate-google-calendar` (a confirmation run) and an exact report of its
  results.
- [x] 4.5 The gate command, with exact counts, then the acceptance report (G2).
