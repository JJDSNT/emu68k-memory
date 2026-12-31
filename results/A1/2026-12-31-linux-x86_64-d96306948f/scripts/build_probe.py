#!/usr/bin/env python3
"""Link a native observer to unchanged emulator objects (private test entry)."""
from pathlib import Path
import hashlib
import subprocess
import sys

root = Path(__file__).resolve().parents[4]
scripts = Path(__file__).resolve().parent
work = root / ".work/a1-codex"
module = work / "source/rom/m68kemu"
build = work / "build/module"
pair = (Path.home() / "aros-sdk/hosted-x86_64/current").resolve()
def run(*args):
    print("COMMAND", *map(str, args), flush=True)
    subprocess.run(["rtk", "proxy", *map(str, args)], check=True)
run("bash", Path.home() / "aros-sdk/tools/disk-check.sh", work, "10")
run(sys.executable, scripts / "make_guests.py")
obj = build / "probe.o"
run(pair / "bin/x86_64-aros-gcc", "-O2", "-fno-pic", "-fno-pie", "-Wa,-mrelax-relocations=no",
    "-DNO_INLINE_STDARG", "-I", module, "-I", build / "include", "-I", build / "generated",
    "-c", scripts / "probe.c", "-o", obj)
objects = [path for path in sorted((build / "objects").glob("*.o"))
           if path.stem not in ("m68kemu_init", "m68kemu_run")]
output = work / "stage-clients/C/A1Probe-v2-baseline"
run(pair / "bin/x86_64-aros-g++", obj, *objects, "-static", "-Wl,--start-group",
    "-lstdc++", "-lposixc", "-lstdcio", "-lstdc", "-lautoinit", "-larossupport",
    "-Wl,--end-group", "-o", output)
print("probe_sha256=" + hashlib.sha256(output.read_bytes()).hexdigest())
