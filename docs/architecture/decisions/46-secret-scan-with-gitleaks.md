# ADR-46 Scan for secrets with gitleaks from a pinned wheel
- status: accepted
- date: 2026-12-11
- origin: add-security-architect

## Context

- The repository is public and the product holds the user's personal tasks, so a secret
  that a commit carries cannot be taken back (RK-21, RK-41). The only check was
  `tests/shared/unit/test_no_secrets.py`, six token shapes inside pytest.
- The user's interview of 2026-12-11 (answer 9b, detail 12a) asked for a secret scanner
  among the gates, chosen by `/stack` between gitleaks and detect-secrets, installable with
  uv, scanning the tracked files at every run and the whole git history once, at the first
  security review.
- `/stack` chose gitleaks, with high confidence: a native history scan, about 220 rules,
  an inline allow mark, `--redact` and a JSON report. detect-secrets has no history scan
  and no release since 2024. Its low-confidence advice, to keep only the existing test as
  the gate, set a rule for a spike instead: a scan under 5 s, at most 10 allowlist entries,
  and an install route.
- The spike of 2026-12-11 met it: about 1.3 s over 1,330 tracked files and 2.9 s over 304
  commits, no finding and so no allowlist entry, a planted fake key caught. detect-secrets
  reported 33 findings, all apparently false positives, and exits 0 even with findings.
- gitleaks has no official PyPI package and upstream is feature-frozen (security patches
  only; its successor, Betterleaks, is in release candidates). The wheel `nogoo9-gitleaks`
  8.30.1.post3 bundles a binary byte-identical to the official v8.30.1 release, but has one
  maintainer and no named author, and its console script can download a binary (RK-53).
- gitleaks exits 1 both for leaks and for errors, and `gitleaks dir` takes one path and does
  not follow `.gitignore`.

## Decision

1. The dev dependency `nogoo9-gitleaks==8.30.1.post3`; `uv.lock` pins the wheel's hash.
2. `scripts/secret_scan.py` runs the bundled binary itself, never the wrapper's console
   script, and only after its sha256 equals the pinned hash of the official v8.30.1 binary.
   The script keeps the binary check, the gitleaks run, the report and `main`;
   `scripts/secret_scan_files.py` holds the git listing, the tree copy and the mirror clone.
3. The default mode scans the files a commit could carry (tracked and untracked, ignored
   files left out, deleted ones skipped), copied into a temporary folder. `--history` scans
   every commit of every ref; it runs once, at the first security review.
4. The scan passes gitleaks a config of its own (the default rules) and an ignore path in
   its temporary folder, runs there with no `GITLEAKS_*` variable, and scans the history in
   a bare mirror clone: a `.gitleaks.toml` or `.gitleaksignore` in the repository or a
   `GITLEAKS_CONFIG` variable would otherwise silence it (the first security review's F-02,
   confirmed by probes and tests). A top-level `.gitleaksignore` is copied under another name in tree
   mode, so its text is scanned but gitleaks does not load it. Symlinks are not candidate files: they could point outside the repository. Run gitleaks only through the script, never
   `uv run gitleaks`, whose wrapper skips the hash check and can download a binary.
5. Leaks are told apart from errors by the JSON report: a non-zero exit with no leak in
   the report is a failure. The output names the path, the line and the rule, never the
   value. Exit 0 clean, 1
   leaks, 2 when the scan cannot run (the binary missing, unreadable or not the pinned
   one, gitleaks or git failing, or a file that cannot be read).
6. The scan is a gate, after mypy and before pytest. A false positive is marked inline with
   `gitleaks:allow` and a reason on the same line. `test_no_secrets.py` stays: gitleaks'
   entropy filter lets a regular-looking fake token through, which the test catches.

## Options considered

| Option | Why not |
|---|---|
| Keep only `test_no_secrets.py` as the gate (`/stack`'s low-confidence advice) | The user asked for a scanner among the gates, and six shapes miss most token kinds and the history |
| detect-secrets | No history scan, no release since 2024, 33 false positives on this tree, and exit 0 with findings |
| The official gitleaks release, downloaded and checked by a script | A second install route outside uv, with its own download step in the gate |
| The wheel's console script | It can download a binary; the script runs the checked binary itself |

## Consequences

- Every gate run takes about 1.5 s more (1.56 s on 2026-12-11); a leak fails the gate before
  the commit, with its path, line and rule. QS-17 measures it.
- The gate pins the hash of the linux x86_64 binary. On another platform it refuses to run
  (exit 2) rather than run an unchecked binary; the project runs under WSL.
- A gitleaks upgrade changes the wheel pin, the version and the hash together, and reviews
  RK-53. So does an upstream PyPI package or Betterleaks 1.0.
- A wheel that bundles another binary stops the gate, not the user's machine.
- Since ADR-47, the config the scan writes also carries two Google rules beside the
  default ones: the OAuth client secret and the refresh token (investigate-google-calendar).
