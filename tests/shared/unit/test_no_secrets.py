"""No tracked file holds a secret-shaped string (ADR-27, design D1 of publish-on-github)."""

import re
from pathlib import Path

import pytest

from support.repo_files import tracked_files
from support.team_files import ROOT
from team_support.notifier_files import fake_token

# ADR-27's shape. A digest such as ``sha256:<hex>`` in uv.lock has it too, so the digits
# must not follow ``sha`` or another digit.
TOKEN_SHAPE = re.compile(r"(?<!\d)(?<!sha)\d+:[A-Za-z0-9_-]{35}")
GITHUB_TOKEN = re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")
API_KEY = re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}")
AWS_KEY = re.compile(r"AKIA[0-9A-Z]{16}")
PRIVATE_KEY = re.compile(r"BEGIN [A-Z ]*PRIVATE KEY")
HEALTHCHECK_URL = re.compile(
    r"hc-ping\.com/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
)
GOOGLE_CLIENT_SECRET = re.compile(r"GOCSPX-[A-Za-z0-9_-]{20,}")
GOOGLE_REFRESH_TOKEN = re.compile(r"\b1//[A-Za-z0-9_-]{40,}")
SECRET_SHAPES = (
    TOKEN_SHAPE,
    GITHUB_TOKEN,
    API_KEY,
    AWS_KEY,
    PRIVATE_KEY,
    HEALTHCHECK_URL,
    GOOGLE_CLIENT_SECRET,
    GOOGLE_REFRESH_TOKEN,
)


def files_holding_a_secret(root: Path, names: list[str]) -> list[str]:
    """The files among ``names`` (relative to ``root``) with a secret-shaped string."""
    found = []
    for name in names:
        path = root / name
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8", "ignore")
        if any(shape.search(text) for shape in SECRET_SHAPES):
            found.append(name)
    return found


def _samples() -> dict[str, str]:
    """One sample of each pattern, built at run time so this file never holds one."""
    uuid = "-".join(["0123abcd", "4567", "89ab", "cdef", "0123456789ab"])
    return {
        "telegram": fake_token(),
        "github": "gh" + "p_" + "A1" * 18,
        "anthropic": "sk" + "-ant-" + "Ab1_-" * 5,
        "openai": "sk" + "-" + "Ab1" * 10,
        "aws": "AK" + "IA" + "0123456789ABCDEF",
        "private key": "-----BEGIN " + "RSA PRIVATE" + " KEY-----",
        "healthcheck": "https://hc-ping" + ".com/" + uuid,
        "google client secret": "GOC" + "SPX-" + "Ab1_-" * 4,
        "google refresh token": "1/" + "/0" + "Ab1_-" * 7 + "Ab1_",
        "google refresh token not starting with 0": "1/" + "/9" + "Ab1_-" * 7 + "Ab1_",
    }


NEAR_MISSES = [
    "task-capture-something-long",
    "hc-ping.com/<uuid>",
    "hc-ping.com/{UUID}",
    "ghp_abc",
    "sk-short",
    "AKIA123",
    "BEGIN PUBLIC KEY",
    "sha256:" + "ab" * 20,
    "12:short",
    # One character short of each length limit, built at run time.
    "123456789:" + "a" * 34,
    "gh" + "p_" + "A" * 29,
    "sk" + "-" + "a" * 19,
    "AK" + "IA" + "0" * 15,
    "GOC" + "SPX-" + "a" * 19,
    "1/" + "/" + "a" * 39,
    # A 1// run inside a longer word: the leading \b exists to leave it out.
    "api/v" + "1/" + "/" + "a" * 45,
]


@pytest.mark.parametrize("kind", list(_samples()))
def test_the_checker_finds_a_sample_of_each_secret_shape(tmp_path: Path, kind: str) -> None:
    (tmp_path / "leak.txt").write_text(f"value = {_samples()[kind]}\n", encoding="utf-8")
    (tmp_path / "clean.txt").write_text("nothing here\n", encoding="utf-8")
    names = ["leak.txt", "clean.txt", "missing.txt"]
    assert files_holding_a_secret(tmp_path, names) == ["leak.txt"]


@pytest.mark.parametrize("text", NEAR_MISSES)
def test_the_checker_ignores_near_misses(tmp_path: Path, text: str) -> None:
    (tmp_path / "ok.txt").write_text(f"{text}\n", encoding="utf-8")
    assert files_holding_a_secret(tmp_path, ["ok.txt"]) == []


def test_no_file_of_the_repository_holds_a_secret_shaped_string() -> None:
    """Passes by design: a boundary guard for the day a secret is pasted into a file."""
    assert files_holding_a_secret(ROOT, tracked_files()) == []
