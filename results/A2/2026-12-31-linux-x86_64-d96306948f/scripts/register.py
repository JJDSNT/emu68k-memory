#!/usr/bin/env python3
"""Update only the local A2 Codex registry row, with central locking."""
import argparse
import fcntl
import os
from pathlib import Path
import shutil

p=argparse.ArgumentParser(); p.add_argument("--closed",action="store_true"); a=p.parse_args()
sdk=Path.home()/"aros-sdk"
workspace=Path(__file__).resolve().parents[4]/".work/a2-codex"
status="closed for independent review; no live guests" if a.closed else "active native memory capability, timing, clipboard and demand research"
row=(f"| codex | `{workspace}` (native observers, build, stages, run uppers) | emu68k-memory A2; {status}; "
     "d96306948f module and current hosted pair read-only; A1 inputs read-only; 2 GiB budget, no TAP/fixed ports | after A2 review |\n")
with (sdk/".git/workspaces.lock").open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    path=sdk/"WORKSPACES.md"; old=path.read_text(); lines=old.splitlines(True)
    matches=[i for i,line in enumerate(lines) if str(workspace) in line]
    if matches:
        if len(matches)!=1 or not lines[matches[0]].startswith("| codex |"):
            raise SystemExit("Registry ownership mismatch")
        lines[matches[0]]=row; new="".join(lines)
    else:
        marker="## Host resources in use"
        if marker not in old: raise SystemExit("Registry heading changed")
        new=old.replace(marker,row+"\n"+marker,1)
    if new!=old:
        shutil.copy2(path,sdk/"WORKSPACES.md.bak")
        temp=sdk/"WORKSPACES.md.a2.tmp"; temp.write_text(new); os.replace(temp,path)
print("A2 local workspace ownership recorded")
