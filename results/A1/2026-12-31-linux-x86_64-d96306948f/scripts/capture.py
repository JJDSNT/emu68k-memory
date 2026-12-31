#!/usr/bin/env python3
"""Capture a command and its status, retaining stdout/stderr with path redaction."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

p = argparse.ArgumentParser()
p.add_argument("name")
p.add_argument("--cwd", default=".")
p.add_argument("--timeout", type=int, default=120)
if "--" not in sys.argv:
    p.error("separate command with --")
separator = sys.argv.index("--")
a = p.parse_args(sys.argv[1:separator])
command = sys.argv[separator + 1:]
if not command:
    p.error("missing command")
out = Path(__file__).resolve().parent.parent / "raw" / (a.name + ".json")
if out.exists():
    p.error("refusing to overwrite evidence: " + str(out))
start = datetime.now(timezone.utc).isoformat()
t = time.monotonic_ns()
try:
    result = subprocess.run(["rtk", "proxy", *command], cwd=a.cwd,
                            capture_output=True, timeout=a.timeout)
    status, stdout, stderr = result.returncode, result.stdout, result.stderr
except subprocess.TimeoutExpired as e:
    status, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
elapsed = time.monotonic_ns() - t
def public(value):
    return value.replace(str(Path.home()), "$HOME")
record = dict(schema="a1-command-v1", run_id=a.name, timestamp_utc=start,
              command=["rtk", "proxy", *command], cwd=str(Path(a.cwd).resolve()),
              timeout_seconds=a.timeout, elapsed_ns=elapsed, exit_code=status,
              stdout=stdout.decode("utf-8", "replace"),
              stderr=stderr.decode("utf-8", "replace"),
              redactions="Literal home-directory prefix replaced with $HOME; "
              "otherwise stdout/stderr preserved. elapsed_ns is whole command duration.")
out.write_text(public(json.dumps(record, indent=2)) + "\n")
print(public(f"{a.name}: exit={status}, command_elapsed_ns={elapsed}"))
print(public(record["stdout"][-5000:]))
print(public(record["stderr"][-3000:]))
raise SystemExit(status)
