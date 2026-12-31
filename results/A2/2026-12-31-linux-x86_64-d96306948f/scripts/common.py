"""Frozen A2 paths and original run/command collection helpers."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess

CAMPAIGN=Path(__file__).resolve().parent.parent
ROOT=Path(__file__).resolve().parents[4]
WORK=ROOT/".work/a2-codex"
A1=ROOT/".work/a1-codex"
SOURCE=A1/"source"
REVISION="d96306948f915be86de7628784408d8e57e6074c"
IMAGE_REVISION="d02e9b6ff6995d89244e7621ce4c677b41a05307"
PAIR=Path.home()/"aros-sdk/hosted-x86_64/2026-12-22-d02e9b6ff6-gcc10.5"
def utc(): return datetime.now(timezone.utc).isoformat()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def public(text): return text.replace(str(Path.home()),"$HOME")
def run(*args,**kwargs):
    args=list(map(str,args)); print("COMMAND",public(json.dumps(args)),flush=True)
    return subprocess.run(["rtk","proxy",*args],check=True,**kwargs)
def disk():
    run("bash",Path.home()/"aros-sdk/tools/disk-check.sh",WORK,"2")
def pair_check():
    assert (Path.home()/"aros-sdk/hosted-x86_64/current").resolve()==PAIR
    assert json.loads((PAIR/"pair.json").read_text())["aros_revision"]==IMAGE_REVISION
