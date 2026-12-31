import os
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "pages, proxies, limit, expected",
    [
        (524288, 10, "", "auto"),
        (131072, 10, "120", 120),
        (524288, 10, "3", 3),
        (524288, 0, "", "auto"),
        (524288, 0, "4", 4),
        (524288, 10, "0", 0),
        (None, 10, "", "auto"),
    ],
)
def test_browser_capacity(tmp_path, pages, proxies, limit, expected):
    setup = tmp_path / "setup"
    setup.mkdir()
    for script in ("install.sh", "doctor.sh", "questionnaire.sh"):
        shutil.copy(Path("setup") / script, setup)
    stats = f"Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free: {pages}."
    for name, command in {
        "uname": "echo Darwin",
        "vm_stat": f"echo '{stats}'" if pages else "exit 1",
    }.items():
        tool = tmp_path / name
        tool.write_text("#!/bin/sh\n" + command + "\n")
        tool.chmod(0o755)
    answers = ["view", "", "", ""]
    answers += ["yes", str(proxies)] if proxies else ["no"]
    answers += [limit, "", ""]
    output = subprocess.check_output(
        ["sh", "setup/questionnaire.sh"],
        cwd=tmp_path,
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
        input="\n".join(answers) + "\n",
        text=True,
    )
    assert f"parallel browsers {expected}," in output
    assert (
        f"parallel_browsers: {expected}\n" in (setup / "answers.local.yaml").read_text()
    )
    for flag in ("--capacity", "--configured-capacity"):
        result = subprocess.check_output(["bash", "setup/doctor.sh", flag], cwd=tmp_path, text=True)
        assert result.split() == [str(-1 if expected == "auto" else expected), str(proxies)]
