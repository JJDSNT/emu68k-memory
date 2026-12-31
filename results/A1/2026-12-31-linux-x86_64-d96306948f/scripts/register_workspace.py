#!/usr/bin/env python3
"""Register only this campaign, under the central registry lock; no git changes."""
import fcntl
import os
from pathlib import Path
import shutil

sdk = Path.home() / "aros-sdk"
research = Path(__file__).resolve().parents[4]
workspace = research / ".work/a1-codex"
row = (f"| codex | `{workspace}` (source, build, writable hosted run layers) | "
       "emu68k-memory campaign A1, pinned d96306948f; read-only current hosted pair; "
       "no TAP or fixed ports; 10 GiB budget | after A1 evidence publication and review |\n")
with (sdk / ".git/workspaces.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    path = sdk / "WORKSPACES.md"
    text = path.read_text()
    if str(workspace) not in text:
        marker = "## Host resources in use"
        if marker not in text:
            raise SystemExit("Registry heading changed; review before editing")
        shutil.copy2(path, sdk / "WORKSPACES.md.bak")
        temporary = sdk / "WORKSPACES.md.a1.tmp"
        temporary.write_text(text.replace(marker, row + "\n" + marker, 1))
        os.replace(temporary, path)
    print("A1 Codex workspace registered (local registry only)")
