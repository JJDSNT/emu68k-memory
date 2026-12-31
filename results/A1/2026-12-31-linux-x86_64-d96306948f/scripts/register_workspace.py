#!/usr/bin/env python3
"""Register only this campaign, under the central registry lock; no git changes."""
import fcntl
import argparse
import os
from pathlib import Path
import shutil

sdk = Path.home() / "aros-sdk"
research = Path(__file__).resolve().parents[4]
workspace = research / ".work/a1-codex"
parser = argparse.ArgumentParser()
parser.add_argument("--closed", action="store_true", help="mark A1 evidence closed, retain owned files for review")
args = parser.parse_args()
row = (f"| codex | `{workspace}` (source, build, writable hosted run layers) | "
       "emu68k-memory campaign A1, pinned d96306948f; read-only current hosted pair; "
       "no TAP or fixed ports; 10 GiB budget | after A1 evidence publication and review |\n")
if args.closed:
    row = (f"| codex | `{workspace}` (source, build, writable hosted run layers) | "
           "emu68k-memory A1 experiments finished; source d96306948f; no running guests, TAP or fixed ports; "
           "approximately 2.2 GiB retained within 10 GiB budget; qualified pair read-only | after A1 independent review |\n")
with (sdk / ".git/workspaces.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    path = sdk / "WORKSPACES.md"
    text = path.read_text()
    updated = text
    if str(workspace) in text and args.closed:
        lines = text.splitlines(True)
        matching = [i for i, line in enumerate(lines) if str(workspace) in line]
        if len(matching) != 1 or not lines[matching[0]].startswith("| codex |"):
            raise SystemExit("Registry ownership changed; review before editing")
        lines[matching[0]] = row
        updated = "".join(lines)
    elif str(workspace) not in text:
        marker = "## Host resources in use"
        if marker not in text:
            raise SystemExit("Registry heading changed; review before editing")
        updated = text.replace(marker, row + "\n" + marker, 1)
    if updated != text:
        shutil.copy2(path, sdk / "WORKSPACES.md.bak")
        temporary = sdk / "WORKSPACES.md.a1.tmp"
        temporary.write_text(updated)
        os.replace(temporary, path)
    print("A1 Codex workspace registered (local registry only)")
