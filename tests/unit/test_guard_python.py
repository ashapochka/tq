"""Tests of the Python code a shell command carries: does a string or a name run tq?

Design D12 of add-workflow-script, with the correction of code review F-01.
"""

import pytest

from guard_python import TQ_IN_CODE, python_code_runs_tq


@pytest.mark.parametrize(
    "code",
    [
        "import tq",
        "from tq.cli import run",
        "tq.cli.main()",
        'subprocess.run(["tq", "list"])',
        "x = '/usr/bin/tq'",
        'f"tq {a}"',
        'os.system("uv run tq list")',
        'subprocess.run("cd /x && tq list", shell=True)',
        'subprocess.run(["sh", "-c", "set -e; tq list"])',
        'os.system("env FOO=1 tq list")',
        'runpy.run_module("tq.cli", run_name="__main__")',
        'subprocess.run([sys.executable, "-m", "tq.cli"])',
        'exec("import tq")',
        'x = rb"tq"',
        'x = """\ntq list\n"""',
        'x = "  tq list"',
        'f"uv run tq {cmd}"',
        'subprocess.run("timeout 60 tq list", shell=True)',
        'os.system("uv run --directory /x tq list")',
        'os.system("sudo -u me tq list")',
        'os.system("env -u X tq list")',
        r'subprocess.run("set -e\ntq list", shell=True)',
        r'os.system("cd /x;\ttq list")',
        'exec("from tq import cli; cli.main()")',
        "os.system(f\"uv run {f'{x}'} tq list\")",
        'os.system("tq>out")',
    ],
)
def test_python_code_that_names_tq_or_runs_it_in_a_string_runs_tq(code: str) -> None:
    assert python_code_runs_tq(code) is True


@pytest.mark.parametrize(
    "code",
    [
        'print("every tq run")',
        'x = "tq.db"',
        'p = "src/tq/x.py"',
        'print(f"see {x} tq here")',
        'x = "every `tq` run"',
        'x = "run timeout 60 to see the tq list"',
    ],
)
def test_python_code_that_only_mentions_tq_in_prose_does_not_run_it(code: str) -> None:
    assert python_code_runs_tq(code) is False


def test_code_that_cannot_be_tokenized_falls_back_to_the_word_pattern() -> None:
    assert TQ_IN_CODE.search("run tq list") is not None
    assert python_code_runs_tq('x = """tq') is True
    assert python_code_runs_tq('x = """hello') is False
