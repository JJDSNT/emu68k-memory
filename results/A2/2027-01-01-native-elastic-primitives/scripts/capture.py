#!/usr/bin/env python3
"""Bounded command capture; original output with deterministic home redaction."""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
from common import CAMPAIGN,public,utc

p=argparse.ArgumentParser(); p.add_argument("name"); p.add_argument("--timeout",type=int,default=120)
p.add_argument("--cwd",default=".")
if "--" not in sys.argv: p.error("command separator -- required")
i=sys.argv.index("--"); a=p.parse_args(sys.argv[1:i]); command=sys.argv[i+1:]
path=CAMPAIGN/"raw"/(a.name+".json")
if path.exists(): p.error("refusing to overwrite original evidence")
stamp=utc(); start=time.monotonic_ns()
process=subprocess.Popen(["rtk","proxy",*command],cwd=a.cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:
    stdout,stderr=process.communicate(timeout=a.timeout); status=process.returncode
except subprocess.TimeoutExpired:
    os.killpg(process.pid,signal.SIGTERM)
    try: stdout,stderr=process.communicate(timeout=3)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid,signal.SIGKILL); stdout,stderr=process.communicate()
    status=124
record=dict(schema="a2-command-v1",run_id=a.name,timestamp_utc=stamp,command=["rtk","proxy",*command],
    cwd=str(__import__('pathlib').Path(a.cwd).resolve()),timeout_seconds=a.timeout,exit_code=status,
    elapsed_ns=time.monotonic_ns()-start,stdout=stdout.decode(errors="replace"),stderr=stderr.decode(errors="replace"),
    redactions="Literal home path prefix replaced with $HOME; output otherwise retained")
path.write_text(public(json.dumps(record,indent=2))+"\n")
print(a.name,"exit",status)
print(public(record["stdout"][-3500:])); print(public(record["stderr"][-1500:]))
raise SystemExit(status)
