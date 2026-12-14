"""Tests of the secret scan (add-security-architect, D3): gitleaks on a commit's files.

The scan runs the real gitleaks binary on a throwaway git repository under ``tmp_path`` with a
fake AWS-shaped key. The key is joined at run time, so no literal key sits in this file and the
gate does not flag it. The error paths use fake binaries (small scripts) that the test points
``find_binary`` and ``binary_matches`` at.
"""

import hashlib
import os
import stat
import sys
from pathlib import Path

import pytest

import secret_scan
from secret_scan import (
    GITLEAKS_SHA256,
    GITLEAKS_VERSION,
    Leak,
    ScanError,
    ScanResult,
    binary_matches,
    find_binary,
    main,
    scan_history,
    scan_tree,
)
from secret_scan_files import candidate_files
from team_support.git_repo import git

# Random-looking on purpose: gitleaks skips a regular-looking value by entropy.
TAIL_ONE = "Q7X2M5ZK4WB6N3TP"
TAIL_TWO = "N3TQ6W5K2ZM7XB4P"
RULE = "aws-access-token"


def key(tail: str) -> str:
    return "AKI" + "A" + tail


def put(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def leaky(tail: str = TAIL_ONE) -> str:
    return f'aws_access_key_id = "{key(tail)}"\n'


def commit(root: Path, message: str) -> str:
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD").strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    return root


@pytest.fixture
def binary() -> Path:
    found = find_binary()
    assert found is not None, "gitleaks is not installed"
    return found


def fake_binary(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "fake-gitleaks"
    path.write_text(f"#!{sys.executable}\n{body}\n", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


# --- the pinned binary -------------------------------------------------------------


def test_the_pinned_release_constants() -> None:
    assert GITLEAKS_VERSION == "8.30.1"
    assert GITLEAKS_SHA256 == "88f91962aa2f93ac6ab281d553b9e125f5197bbbce38f9f2437f7299c32e5509"


def test_the_installed_binary_is_found_and_is_the_pinned_release(binary: Path) -> None:
    assert binary.is_file()
    assert binary_matches(binary)


def test_binary_matches_compares_the_sha256_of_the_file(tmp_path: Path) -> None:
    path = tmp_path / "bin"
    path.write_bytes(b"hello")
    assert binary_matches(path, hashlib.sha256(b"hello").hexdigest())


def test_binary_matches_refuses_another_hash(tmp_path: Path) -> None:
    path = tmp_path / "bin"
    path.write_bytes(b"hello")
    assert not binary_matches(path, hashlib.sha256(b"other").hexdigest())
    assert not binary_matches(path)


# --- candidate_files ---------------------------------------------------------------


def test_candidate_files_keep_untracked_leave_out_ignored_and_skip_deleted(repo: Path) -> None:
    put(repo, ".gitignore", "*.log\n")
    put(repo, "kept.txt", "x\n")
    put(repo, "gone.txt", "x\n")
    commit(repo, "base")
    (repo / "gone.txt").unlink()
    put(repo, "new/untracked.txt", "x\n")
    put(repo, "debug.log", "x\n")
    assert sorted(candidate_files(repo)) == [".gitignore", "kept.txt", "new/untracked.txt"]


# --- scan_tree ---------------------------------------------------------------------


def test_scan_tree_finds_a_leak_with_path_line_and_rule(repo: Path, binary: Path) -> None:
    put(repo, "clean.txt", "nothing\n")
    put(repo, "src/config.py", "# settings\n" + leaky())
    found = scan_tree(repo, binary)
    assert found == ScanResult(leaks=[Leak("src/config.py", 2, RULE)], scanned=2)
    assert TAIL_ONE not in repr(found)


def test_scan_tree_of_clean_files_has_no_leaks(repo: Path, binary: Path) -> None:
    put(repo, "a.txt", "one\n")
    put(repo, "b.txt", "two\n")
    assert scan_tree(repo, binary) == ScanResult(leaks=[], scanned=2)


def test_scan_tree_ignores_an_ignored_file(repo: Path, binary: Path) -> None:
    put(repo, ".gitignore", "secret.env\n")
    put(repo, "secret.env", leaky())
    assert scan_tree(repo, binary).leaks == []


def test_scan_tree_fails_when_the_binary_exits_1_without_a_report(
    repo: Path, tmp_path: Path
) -> None:
    put(repo, "a.txt", "one\n")
    with pytest.raises(ScanError, match="gitleaks failed with exit status 1"):
        scan_tree(repo, fake_binary(tmp_path, "raise SystemExit(1)"))


def test_scan_history_fails_when_the_binary_exits_1_without_a_report(
    repo: Path, tmp_path: Path
) -> None:
    put(repo, "a.txt", "one\n")
    commit(repo, "base")
    with pytest.raises(ScanError, match="gitleaks failed with exit status 1"):
        scan_history(repo, fake_binary(tmp_path, "raise SystemExit(1)"))


# --- scan_history ------------------------------------------------------------------


def test_scan_history_finds_a_leak_in_an_old_commit(repo: Path, binary: Path) -> None:
    put(repo, "config.py", leaky())
    old = commit(repo, "leak")
    put(repo, "config.py", "clean\n")
    commit(repo, "remove the leak")
    found = scan_history(repo, binary)
    assert found.scanned == 2
    assert [(leak.path, leak.line, leak.rule) for leak in found.leaks] == [("config.py", 1, RULE)]
    assert found.leaks[0].commit == old


def test_scan_history_of_a_clean_history_has_no_leaks(repo: Path, binary: Path) -> None:
    put(repo, "a.txt", "one\n")
    commit(repo, "one")
    put(repo, "a.txt", "two\n")
    commit(repo, "two")
    assert scan_history(repo, binary) == ScanResult(leaks=[], scanned=2)


# --- main --------------------------------------------------------------------------


def lines(capsys: pytest.CaptureFixture[str]) -> tuple[list[str], list[str]]:
    seen = capsys.readouterr()
    return seen.out.splitlines(), seen.err.splitlines()


def test_main_clean_tree(repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put(repo, "a.txt", "one\n")
    put(repo, "b.txt", "two\n")
    assert main(["--root", str(repo)]) == 0
    assert lines(capsys) == (["secret scan: no leaks in 2 files"], [])


def test_main_one_leak(repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put(repo, "config.py", leaky())
    assert main(["--root", str(repo)]) == 1
    out, err = lines(capsys)
    assert out == [f"config.py:1: {RULE}", "secret scan: 1 leak found"]
    assert err == []


def test_main_two_leaks(repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put(repo, "a.py", leaky(TAIL_ONE))
    put(repo, "b.py", leaky(TAIL_TWO))
    assert main(["--root", str(repo)]) == 1
    out, _ = lines(capsys)
    assert sorted(out[:-1]) == [f"a.py:1: {RULE}", f"b.py:1: {RULE}"]
    assert out[-1] == "secret scan: 2 leaks found"


def test_main_never_prints_the_secret(
    repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    put(repo, "config.py", leaky())
    main(["--root", str(repo)])
    seen = capsys.readouterr()
    assert TAIL_ONE not in seen.out + seen.err


def test_main_history_clean(repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put(repo, "a.txt", "one\n")
    commit(repo, "one")
    assert main(["--history", "--root", str(repo)]) == 0
    assert lines(capsys) == (["secret scan: no leaks in 1 commits"], [])


def test_main_history_leak_line_starts_with_seven_characters_of_the_commit(
    repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    put(repo, "config.py", leaky())
    old = commit(repo, "leak")
    put(repo, "config.py", "clean\n")
    commit(repo, "remove the leak")
    assert main(["--history", "--root", str(repo)]) == 1
    out, err = lines(capsys)
    assert out == [f"{old[:7]} config.py:1: {RULE}", "secret scan: 1 leak found"]
    assert err == []


def test_main_without_root_uses_the_git_top_level_of_the_current_folder(
    repo: Path, binary: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    put(repo, "sub/config.py", leaky())
    monkeypatch.chdir(repo / "sub")
    assert main([]) == 1
    assert lines(capsys)[0] == [f"sub/config.py:1: {RULE}", "secret scan: 1 leak found"]


def test_main_without_the_binary_exits_2(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(secret_scan, "find_binary", lambda: None)
    assert main(["--root", str(repo)]) == 2
    assert lines(capsys) == ([], ["secret scan: gitleaks is not installed; run uv sync"])


def test_main_with_a_wrong_hash_exits_2_and_names_the_actual_hash(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake = fake_binary(tmp_path, "raise SystemExit(0)")
    monkeypatch.setattr(secret_scan, "find_binary", lambda: fake)
    actual = hashlib.sha256(fake.read_bytes()).hexdigest()
    assert main(["--root", str(repo)]) == 2
    assert lines(capsys) == (
        [],
        [f"secret scan: the gitleaks binary is not the pinned release (sha256 {actual})"],
    )


# --- the repository cannot switch the scan off (F-02, D3) ---------------------------

ALLOW_ALL = '[allowlist]\npaths = [".*"]\n'


def test_scan_tree_ignores_an_allow_all_config_in_the_repository(repo: Path, binary: Path) -> None:
    # rules out: the repository's .gitleaks.toml hiding a leak from the tree scan
    put(repo, "config.py", leaky())
    put(repo, ".gitleaks.toml", ALLOW_ALL)
    assert [leak.path for leak in scan_tree(repo, binary).leaks] == ["config.py"]


def test_scan_history_ignores_an_allow_all_config_in_the_repository(
    repo: Path, binary: Path
) -> None:
    # rules out: the repository's committed .gitleaks.toml hiding a leak from the history scan
    put(repo, "config.py", leaky())
    put(repo, ".gitleaks.toml", ALLOW_ALL)
    commit(repo, "leak and config")
    assert [leak.path for leak in scan_history(repo, binary).leaks] == ["config.py"]


def test_the_gitleaks_config_variable_cannot_hide_a_leak(
    repo: Path, binary: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # rules out: GITLEAKS_CONFIG pointing at an allow-all file hiding a leak, in either mode
    config = tmp_path / "allow-all.toml"
    config.write_text(ALLOW_ALL, encoding="utf-8")
    monkeypatch.setenv("GITLEAKS_CONFIG", str(config))
    put(repo, "config.py", leaky())
    assert [leak.path for leak in scan_tree(repo, binary).leaks] == ["config.py"]
    commit(repo, "leak")
    assert [leak.path for leak in scan_history(repo, binary).leaks] == ["config.py"]


def test_no_gitleaks_variable_reaches_the_binary(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # rules out: a GITLEAKS_* variable kept in gitleaks' environment (design D3)
    seen = tmp_path / "env.txt"
    monkeypatch.setenv("GITLEAKS_CONFIG", str(tmp_path / "x.toml"))
    monkeypatch.setenv("GITLEAKS_LOG_LEVEL", "debug")
    monkeypatch.setenv("ENV_DUMP", str(seen))
    put(repo, "config.py", "clean\n")
    body = "import os\nopen(os.environ['ENV_DUMP'], 'w').write('\\n'.join(os.environ))"
    scan_tree(repo, fake_binary(tmp_path, body))
    names = seen.read_text(encoding="utf-8").split("\n")
    assert "ENV_DUMP" in names
    assert [n for n in names if n.startswith("GITLEAKS_")] == []


def test_scan_history_ignores_a_gitleaksignore_in_the_repository(repo: Path, binary: Path) -> None:
    # rules out: a .gitleaksignore fingerprint hiding a history finding
    put(repo, "config.py", leaky())
    old = commit(repo, "leak")
    put(repo, ".gitleaksignore", f"{old}:config.py:{RULE}:1\n")
    assert [leak.path for leak in scan_history(repo, binary).leaks] == ["config.py"]


# --- a link out of the repository is not scanned (F-04) -----------------------------


def make_links(repo: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside.txt"
    outside.write_text(leaky(), encoding="utf-8")
    put(repo, "kept.txt", "x\n")
    (repo / "tracked-link").symlink_to(outside)
    commit(repo, "base")
    (repo / "untracked-link").symlink_to(outside)


def test_candidate_files_leave_out_symlinks(repo: Path, tmp_path: Path) -> None:
    # rules out: a tracked or untracked link counted as a candidate file
    make_links(repo, tmp_path)
    assert candidate_files(repo) == ["kept.txt"]


def test_scan_tree_does_not_read_through_a_symlink(
    repo: Path, binary: Path, tmp_path: Path
) -> None:
    # rules out: the target of a link outside the repository being copied and scanned
    make_links(repo, tmp_path)
    assert scan_tree(repo, binary) == ScanResult(leaks=[], scanned=1)


# --- an OS error ends in exit 2 (seen in passing) -----------------------------------


def test_main_exits_2_without_a_traceback_when_a_file_cannot_be_read(
    repo: Path, binary: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # rules out: an OSError escaping main as a traceback
    put(repo, "secret.txt", "x\n")
    (repo / "secret.txt").chmod(0)
    assert main(["--root", str(repo)]) == 2
    out, err = lines(capsys)
    assert out == []
    assert len(err) == 1
    assert err[0].startswith("secret scan: ")


EMPTY_REPORT_THEN_FAIL = """
import sys
args = sys.argv
open(args[args.index("--report-path") + 1], "w").write("[]")
raise SystemExit(1)
"""


def test_scan_tree_fails_when_the_binary_exits_1_with_an_empty_report(
    repo: Path, tmp_path: Path
) -> None:
    # rules out: a non-zero exit with an empty report counted as a clean scan
    put(repo, "a.txt", "one\n")
    with pytest.raises(ScanError, match="gitleaks failed with exit status 1"):
        scan_tree(repo, fake_binary(tmp_path, EMPTY_REPORT_THEN_FAIL))


def test_main_exits_2_when_the_binary_exits_1_with_an_empty_report(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # rules out: exit 0 with "secret scan: no leaks in ..." after a gitleaks error
    put(repo, "a.txt", "one\n")
    fake = fake_binary(tmp_path, EMPTY_REPORT_THEN_FAIL)
    monkeypatch.setattr(secret_scan, "find_binary", lambda: fake)
    monkeypatch.setattr(secret_scan, "binary_matches", lambda path: True)
    assert main(["--root", str(repo)]) == 2
    assert lines(capsys) == ([], ["secret scan: gitleaks failed with exit status 1"])


# --- git and binary errors end in one line (CR F-05, F-06) ---------------------------


def test_main_outside_a_git_repository_exits_2_with_gits_message(
    tmp_path: Path, binary: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # rules out: a traceback, or a message without git's own words, outside a repository
    folder = tmp_path / "plain"
    folder.mkdir()
    assert main(["--root", str(folder)]) == 2
    out, err = lines(capsys)
    assert out == []
    assert len(err) == 1
    assert err[0].startswith("secret scan: git ")
    assert "not a git repository" in err[0]


def test_main_with_an_unreadable_binary_exits_2_without_a_traceback(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # rules out: a PermissionError from the hash check escaping main as a traceback
    fake = fake_binary(tmp_path, "raise SystemExit(0)")
    fake.chmod(0)
    monkeypatch.setattr(secret_scan, "find_binary", lambda: fake)
    assert main(["--root", str(repo)]) == 2
    out, err = lines(capsys)
    assert out == []
    assert len(err) == 1
    assert err[0].startswith("secret scan: ")
    # rules out: an unreadable file reported as a wrong binary release
    assert "not the pinned release" not in err[0]


# --- a name that is not UTF-8 (SA F-06) ----------------------------------------------


def test_a_tracked_file_with_a_non_utf8_name_is_listed_and_scanned(
    repo: Path, binary: Path
) -> None:
    # rules out: a UnicodeDecodeError from the git listing or the tree copy
    name = os.fsdecode(b"caf\xe9.txt")
    (repo / name).write_text("nothing\n", encoding="utf-8")
    commit(repo, "odd name")
    assert len(candidate_files(repo)) == 1
    assert scan_tree(repo, binary) == ScanResult(leaks=[], scanned=1)


# --- the repository's own .gitleaksignore does not hide a tree leak (D3) --------------

LISTING = """
import os, sys
args = sys.argv
tree = next(a for a in args if a.endswith("/tree"))
names = sorted(os.listdir(tree))
open(os.environ["TREE_LISTING"], "w").write("\\n".join(names))
raise SystemExit(0)
"""


@pytest.mark.parametrize(
    "fingerprint",
    [
        pytest.param(f"config.py:{RULE}:1", id="relative"),
        pytest.param("{root}/config.py:" + RULE + ":1", id="absolute"),
    ],
)
def test_scan_tree_still_reports_a_leak_a_gitleaksignore_names(
    repo: Path, binary: Path, fingerprint: str
) -> None:
    # rules out: the repository's .gitleaksignore hiding a leak from the tree scan
    put(repo, "config.py", leaky())
    put(repo, ".gitleaksignore", fingerprint.format(root=repo) + "\n")
    assert [leak.path for leak in scan_tree(repo, binary).leaks] == ["config.py"]


def test_scan_tree_copies_the_gitleaksignore_under_a_name_gitleaks_does_not_load(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # rules out: .gitleaksignore copied under its own name, where gitleaks would load it
    put(repo, "config.py", "clean\n")
    put(repo, ".gitleaksignore", "x\n")
    listing = tmp_path / "listing.txt"
    monkeypatch.setenv("TREE_LISTING", str(listing))
    scan_tree(repo, fake_binary(tmp_path, LISTING))
    assert listing.read_text(encoding="utf-8").split("\n") == ["config.py", "gitleaksignore.txt"]


def test_scan_tree_reports_a_leak_in_the_gitleaksignore_at_its_own_path(
    repo: Path, binary: Path
) -> None:
    # rules out: a leak in .gitleaksignore reported as gitleaksignore.txt, or not found
    put(repo, ".gitleaksignore", leaky())
    assert [leak.path for leak in scan_tree(repo, binary).leaks] == [".gitleaksignore"]


def test_main_when_gitleaks_fails_exits_2(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    put(repo, "a.txt", "one\n")
    fake = fake_binary(tmp_path, "raise SystemExit(1)")
    monkeypatch.setattr(secret_scan, "find_binary", lambda: fake)
    monkeypatch.setattr(secret_scan, "binary_matches", lambda path: True)
    assert main(["--root", str(repo)]) == 2
    assert lines(capsys) == ([], ["secret scan: gitleaks failed with exit status 1"])


# --- Google's secret shapes (investigate-google-calendar, D6) ------------------------

EXPECTED_CONFIG = r"""[extend]
useDefault = true

[[rules]]
id = "google-oauth-client-secret"
description = "Google OAuth client secret"
regex = '''GOCSPX-[A-Za-z0-9_-]{20,}'''

[[rules]]
id = "google-refresh-token"
description = "Google OAuth refresh token"
regex = '''\b1//[A-Za-z0-9_-]{40,}'''
"""

CONFIG_DUMP = """
import os, sys
args = sys.argv
config = args[args.index("--config") + 1]
open(os.environ["CONFIG_DUMP"], "w").write(open(config).read())
raise SystemExit(0)
"""

GOOGLE_SECRET = "GOC" + "SPX-" + "Zq7Xm2Kp9Wb4Nt6Rv3Ys8Lc5Hd1"
GOOGLE_TOKEN = "1/" + "/0" + "AfJohXmZq7Xm2Kp9Wb4Nt6Rv3Ys8Lc5Hd1Gf0Ea2Dc4Bb6Aa8Zz"
GOOGLE_TOKEN_NO_ZERO = "1/" + "/9" + "AfJohXmZq7Xm2Kp9Wb4Nt6Rv3Ys8Lc5Hd1Gf0Ea2Dc4Bb6Aa8Zz"


def test_the_written_config_is_the_default_rules_plus_the_two_google_rules(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # rules out: a config without useDefault, or without either Google rule or its ID
    put(repo, "a.txt", "clean\n")
    dump = tmp_path / "config.txt"
    monkeypatch.setenv("CONFIG_DUMP", str(dump))
    scan_tree(repo, fake_binary(tmp_path, CONFIG_DUMP))
    assert dump.read_text(encoding="utf-8") == EXPECTED_CONFIG


@pytest.mark.parametrize(
    ("text", "rule"),
    [
        pytest.param(GOOGLE_SECRET + "\n", "google-oauth-client-secret", id="bare client secret"),
        pytest.param(GOOGLE_TOKEN + "\n", "google-refresh-token", id="bare refresh token"),
        pytest.param(
            GOOGLE_TOKEN_NO_ZERO + "\n",
            "google-refresh-token",
            id="bare refresh token not starting with 0",
        ),
        pytest.param(
            '{"installed": {"client_secret": "' + GOOGLE_SECRET + '"}}\n',
            "google-oauth-client-secret",
            id="console json",
        ),
    ],
)
def test_scan_tree_reports_a_google_secret_with_its_rule(
    repo: Path, binary: Path, text: str, rule: str
) -> None:
    # rules out: a Google secret alone on a line or in console JSON going unreported
    put(repo, "leak.txt", text)
    assert rule in [leak.rule for leak in scan_tree(repo, binary).leaks]
