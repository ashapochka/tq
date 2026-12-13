# Security review: add-security-architect, 2026-12-11

- run: `[add-security-architect] security review`, security-architect, opus / medium
- mode: focused
- history scan: secret scan: no leaks in 308 commits

## Report

## Scope

Focused review of add-security-architect: the proposal and design, `scripts/secret_scan.py` and `scripts/guard_phase_report.py` in full, the blocker refusal in `scripts/guard_phase.py` (`_gate`), the `PROTECTED_SCRIPTS` line in `scripts/guard_makers.py`, the new gate line in `scripts/run_gates.py`, the `nogoo9-gitleaks` pin in `pyproject.toml` and `uv.lock`, the new agent, the `security-review` skill, and the Security blockers rules in `change-lifecycle/accept.md` and the roster's L-73 entry. The design is sound: the pinned binary is checked against a hard-coded sha256 and called directly, never through the wheel's wrapper; output is redacted to path:line:rule; the temporary copy is cleaned up; a missing or wrong binary, a timeout or the no-binary wheel all end in exit 2. No blocker. Two majors: a waiver the Lead can write without the user, which the guard cannot tell from a real one, and (a hypothesis until probe P1 runs) a config or ignore file committed to the repository silencing the scan. Repository paths below are relative to the repository root, because this report is saved as is to a public record (see F-07).

## Threat model

- **Flows.** (1) The files a commit could carry, untracked not-ignored ones included, are copied to a 0700 temp folder, read by a third-party Go binary, and summarised as path:line:rule on stdout. (2) The git history (`--all`, stash included) is read by the same binary. (3) The binary comes from PyPI through `uv.lock`: six wheels pinned by hash, one of them `py3-none-any`, with no binary. (4) The security-architect reads repository text, untrusted text included (task titles, transcripts, other agents' reports, pull request bodies), and returns a report the Lead saves as is to `docs/reviews/security/`, committed and pushed to a public repository. (5) The guard reads `acceptance.md`, which the Lead writes, to decide whether CLOSE may open.
- **Boundaries.** A dependency's code (the wheel and its console script); files on disk (the repository's own gitleaks config files, symlinks); agent-written text deciding authority (`acceptance.md`); agent output going public (the review records).
- **STRIDE.** Tampering with the scanner's input or config can silence it (F-02, F-03, F-05). Elevation or repudiation: the Lead can certify a user waiver that never happened (F-01). Information disclosure: a record can publish personal data (F-07). Spoofing the binary is covered by the sha256 check; denial of service is bounded by `TIMEOUT = 120`.
- **LINDDUN.** The product's personal data is not touched by this change. Data disclosure and identifying risks sit only in the public review records (F-07).
- **Red-team reading of the agent.** Read, Grep and Glob only, no hooks, and its prompt treats file text as data. With no Bash, text it reads cannot become a command. Its reach is unlimited read access plus an output that gets published, which is why F-07 matters more than its tool scope.

## Findings

### F-01 LLM06 | major | confidence high
- where: scripts/guard_phase_report.py:28-31; .claude/skills/change-lifecycle/accept.md:87-89
- evidence: "return any(line.startswith(BLOCKER) for line in report_lines(change, project) or [])"
- why: The guard checks only that no line starts with `Open security blocker:`. The "waived by the user" form is plain text the Lead writes; nothing records that the user said it. In a picked run the Lead can rewrite an open line as `Security blocker waived by the user: ...`, append `Accepted by the Lead under L-73.`, and `report.accepted` opens CLOSE with no user involved: by mistake, by a misread, or because a report or other text the Lead read claimed "the user waived F-01". That defeats D7 ("also in a picked run ... the run stops and asks"). The prompt hook already records the user's own "accept"; it is not used here.
- proposal: In `guard_phase_report.accepted`, when any line starts with `Security blocker waived by the user:`, return `session.get("accepted") == change` only (the user's own "accept" in this session; the L-73 last-line path is ignored). Test in `tests/tooling/unit/test_guard_phase.py`: a picked run, a waived line plus the L-73 last line, archive refused; the same with the user's "accept" recorded, allowed. One sentence in accept.md: a waived blocker always takes the user's own "accept".

### F-02 ASVS V14 | major | confidence medium
- where: scripts/secret_scan.py:113, 126-127, 136-137
- evidence: "status = subprocess.run(command, capture_output=True, check=False, timeout=TIMEOUT)"
- why: A hypothesis about gitleaks 8.x, for probe P1 to confirm. Without `--config`, gitleaks reads `GITLEAKS_CONFIG` or `GITLEAKS_CONFIG_TOML` from the environment, else a `.gitleaks.toml` in the scanned source, and a `.gitleaksignore` from the source and the working folder. The tree copy carries any `.gitleaks.toml` into the scanned folder, the history scan uses the repository root as its source, and the subprocess inherits the gate's working folder and environment. So a one-file change by a maker or a contributor's pull request can silence the gate with `paths = [".*"]` or a fingerprint list. Nothing keeps "no `.gitleaks.toml` today" true.
- proposal: In `run_gitleaks`, pass an environment without `GITLEAKS_CONFIG` and `GITLEAKS_CONFIG_TOML`, `cwd=` the temp folder and `--gitleaks-ignore-path <temp folder>`; in `scan_tree` and `scan_history`, raise `ScanError` (exit 2) when `.gitleaks.toml` or `.gitleaksignore` exists at the root or among the candidate files. Each with a unit test.

### F-03 CWE-754 | minor | confidence medium
- where: scripts/secret_scan.py:113-114
- evidence: "return [] if status.returncode == 0 else read_report(report, status.returncode, prefix)"
- why: When gitleaks exits non-zero (an error) after writing a valid report holding `[]`, the gate prints "no leaks", exit 0: a failure that reads as clean.
- proposal: Raise `ScanError(f"gitleaks failed with exit status {n}")` when the return code is non-zero and the report holds no leaks; test it with a fake binary that writes `[]` and exits 1.

### F-04 CWE-59 | minor | confidence high
- where: scripts/secret_scan.py:91, 125
- evidence: "shutil.copy2(root / name, tree / name)"
- why: `is_file()` and `copy2` follow symlinks. A tracked symlink pointing outside the repository makes the gate read and copy whatever it points to (a key file, or the real database). Git commits only the link text, so a hit there is a false leak that cannot be fixed in the file. The output stays redacted.
- proposal: Skip symlinks in `candidate_files` (`not (root / name).is_symlink()`), or copy with `follow_symlinks=False`; test with a link to a file outside the repository.

### F-05 NIST PS.1 | minor | confidence high
- where: scripts/guard_makers.py:31-46
- evidence: "OPS_ROOTS = (\"scripts\",)" and the `PROTECTED_SCRIPTS` list, which does not name `scripts/secret_scan.py`
- why: The scanner is a security control with its own trust anchor (`GITLEAKS_SHA256`). The ops lane may write both `scripts/secret_scan.py` and the build files, so one maker run could swap the wheel and the pinned hash together, or weaken the scan.
- proposal: Add `"scripts/secret_scan.py"` to `PROTECTED_SCRIPTS` after this change's BUILD, or, if too strict, to the watched paths listed at G2.

### F-06 CWE-693 | minor | confidence medium
- where: scripts/guard_phase_report.py:14, 31
- evidence: "BLOCKER = \"Open security blocker:\"  # starts a report's line while a blocker is open"
- why: The match is an exact prefix on a stripped line. `- Open security blocker: ...` or `**Open security blocker:** ...`, natural forms under a `## Security` heading, hold nothing. And if the Lead never writes the line, the guard cannot know a blocker exists.
- proposal: Match `BLOCKER in line`, or a pattern that allows a list mark or bold, with a test per form. Optionally, also refuse when the change's record has a `| blocker |` finding with no decision line.

### F-07 LLM02 | minor | confidence medium
- where: .claude/skills/security-review/SKILL.md:71; design.md D5 ("<the agent's report as is>")
- evidence: "Never quote a secret's value; name its file, line and rule."
- why: The report is committed as is to a public repository. The skill forbids quoting secrets but not personal data: task text, the user's name or e-mail, home-folder paths (which expose the account name). Committed spec-review records already contain home-folder paths (12 hits in `docs`). In full mode the agent reads transcripts and reports that can carry personal text, which the secret gate cannot catch.
- proposal: In SKILL.md: "Never quote personal data (task text, the user's name, e-mail or home-folder paths); write paths relative to the repository root." One line in the Lead's record step: replace the home prefix before saving. A backlog item for the existing spec-review records.

### F-08 LLM03 | minor | confidence high
- where: uv.lock (the `nogoo9-gitleaks` entry); the venv's `gitleaks` console script; the wheel's `_downloader.py`
- evidence: "override = os.environ.get(\"NOGOO9_GITLEAKS_BIN\")" and "3. Download fallback (any wheel or uncovered platform)"
- why: The script avoids the wrapper, but the wheel still installs a `gitleaks` console script. Whoever runs `uv run gitleaks ...` (the obvious command) gets no pinned-hash check: it runs what `NOGOO9_GITLEAKS_BIN` points to and, with the `py3-none-any` wheel, downloads at run time, checked against a checksum file from the same origin. Not a known exploit; the pinned-binary guarantee is lost.
- proposal: In ADR-46 and the profile's Scripts line: run gitleaks only through `scripts/secret_scan.py`, never `uv run gitleaks`. Optionally, the shell guard refuses `gitleaks` for makers.

## Probes proposed

- **P1 (F-02): in-repo config and ignore files.** In a fresh git folder inside the session scratchpad holding a built fake AWS-shaped key: scan it (expect 1 leak, exit 1); add a `.gitleaks.toml` with `paths = [".*"]` and scan again (no leaks, exit 0, confirms F-02 for the tree); commit and scan `--history` (confirms it for the history); remove the file and scan with `GITLEAKS_CONFIG` pointing at such a file (confirms the environment path). If the baseline reports no leak, the fake key misses the rule.
- **P2 (F-04): symlinks.** A fresh git folder with `link.txt`, a symlink to a file outside it holding the fake key; scan it. A leak at `link.txt:1` confirms that outside files are read through links.
- **P3 (F-03)**, as a unit test: a fake binary that writes `[]` to its report path and exits 1.

## Not covered

- The new tests, their quality and coverage (code reviewer).
- Known CVEs in gitleaks 8.30.1 or the wheel: no network access, no advisory database checked. The binary's provenance rests on the spike's byte-identity check, not repeated.
- `propose.md` (the review trigger), `groom.md`, `team-retro`, ADR-46 and ADR-42 and the risks text, beyond what the design states.
- Which wheel uv selects on platforms other than linux x86_64: the script fails closed there (exit 2).
- The scan results (no leaks in 308 commits, 1341 files), taken as given.

Widened to: the wheel's `__init__`, `_cli` and `_downloader` modules and the venv's `bin` (console script, override, download path, no `.pth` file); `scripts/guard_makers.py` `OPS_ROOTS`/`OPS_FILES` (F-05); a count of home-folder paths in `docs` (F-07); a search for `.gitleaks*` files (none).

## Seen in passing

- Code reviewer: `scripts/secret_scan.py`: an `OSError` (a binary with no exec bit, an unreadable file in `read_bytes` or `copy2`) is not caught in `main`, so it ends in a traceback instead of exit 2.
- Solution architect: `GITLEAKS_SHA256` matches only the linux x86_64 binary, so the gate exits 2 on any other platform; ADR-46 could say so.

## Work record
- backlog: B-172
- tasks: none
- findings: F-01 major, F-02 major, F-03 minor, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor

## Decisions

F-01: accepted, fixed in add-security-architect
F-02: accepted, fixed in add-security-architect
F-03: accepted, fixed in add-security-architect
F-04: accepted, fixed in add-security-architect
F-05: dismissed: `scripts/secret_scan.py` is a check input and watched at G2, so every devops run's check sums and G2's watched-path list show a change to it; a protected script would break ADR-31's rule that check scripts lie in the devops lane
F-06: accepted, fixed in add-security-architect
F-07: accepted, fixed in add-security-architect
F-08: accepted, fixed in add-security-architect
