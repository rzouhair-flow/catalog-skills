import os
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "pages, proxies, limit, expected",
    [
        (524288, 10, "", 11),  # 8 GiB available, direct + ten proxies
        (131072, 10, "", 2),  # 2 GiB available
        (524288, 10, "3", 3),
        (524288, 0, "", 1),
        (524288, 0, "4", 4),
        (524288, 10, "0", 0),
        (None, 10, "", 1),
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
    assert f"browser limit {expected}," in output
    assert (
        f"parallel_browsers: {limit or proxies + 1}\n" in (setup / "answers.local.yaml").read_text()
    )
