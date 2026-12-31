#!/usr/bin/env python3
"""Read-only closing source/input/resource checks; no global cleanup."""
import hashlib
import json
from pathlib import Path
import subprocess

campaign=Path(__file__).resolve().parent.parent
root=Path(__file__).resolve().parents[4]
work=root/".work/a1-codex"
pair=(Path.home()/"aros-sdk/hosted-x86_64/current").resolve()
initial=json.loads(json.loads((campaign/"raw/014-environment.json").read_text())["stdout"])
checks={}
for name,expected in initial["hashes"].items():
    actual=hashlib.sha256((pair/name).read_bytes()).hexdigest()
    checks[name]=dict(expected=expected,actual=actual,unchanged=actual==expected)
assert all(x["unchanged"] for x in checks.values())
def run(*args):
    p=subprocess.run(["rtk","proxy",*map(str,args)],capture_output=True,text=True)
    return dict(command=list(map(str,args)),exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
commands=[run("git","-C",work/"source","diff","--exit-code"),
          run("git","-C",work/"source","rev-parse","HEAD"),
          run("git","-C",work/"source/rom/m68kemu/Moira","rev-parse","HEAD"),
          run("bash",Path.home()/"aros-sdk/tools/disk-check.sh",work,"10"),
          run("du","-sk",work),run("df","-B1","/","/mnt/c"),
          run("ps","-C","AROSBootstrap","-o","pid,comm")]
assert commands[0]["exit_code"]==0 and commands[3]["exit_code"]==0
print(json.dumps(dict(pair=str(pair),qualified_inputs=checks,commands=commands),indent=2))
