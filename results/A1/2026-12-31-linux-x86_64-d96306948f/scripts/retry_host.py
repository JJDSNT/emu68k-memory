#!/usr/bin/env python3
"""Retry only failed host targets, with unchanged tests and native LeakSanitizer."""
import json
from pathlib import Path
import re
import subprocess

campaign=Path(__file__).resolve().parent.parent
root=Path(__file__).resolve().parents[4]
work=root/".work/a1-codex"
build=work/"build/host"
test=work/"source/developer/debug/test/m68kemu_host"
original=json.loads((campaign/"raw/016-host-tests.json").read_text())
targets=re.findall(r"^make: \*\*\* \[.*?:\d+: (test-[^]]+)\] Error",original["stderr"],re.M)
assert len(targets)==len(set(targets)) and targets
link=build/"regressions"
if not link.exists(): link.symlink_to(test/"regressions",target_is_directory=True)
print("Retry targets:",json.dumps(targets),flush=True)
subprocess.run(["rtk","proxy","bash",str(Path.home()/"aros-sdk/tools/disk-check.sh"),str(work),"10"],check=True)
command=["rtk","proxy","make","-k","-j1","-f",str(test/"Makefile"),*targets]
print("COMMAND",json.dumps(command),flush=True)
raise SystemExit(subprocess.run(command,cwd=build).returncode)
