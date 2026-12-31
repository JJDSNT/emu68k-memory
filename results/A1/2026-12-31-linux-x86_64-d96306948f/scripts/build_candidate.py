#!/usr/bin/env python3
"""P1: recompile ONLY main-arena placement policy; reuse identical other objects."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

scripts = Path(__file__).resolve().parent
campaign = scripts.parent
root = scripts.parents[4]
# scripts.parents[3] is repository root (Path(__file__).parents[4]).
root = Path(__file__).resolve().parents[4]
work = root / ".work/a1-codex"
module = work / "source/rom/m68kemu"
build = work / "build/module"
variant = work / "build/candidate"
pair = (Path.home() / "aros-sdk/hosted-x86_64/current").resolve()
def run(*args):
    print("COMMAND", *map(str, args), flush=True)
    subprocess.run(["rtk", "proxy", *map(str, args)], check=True)
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
run("bash", Path.home() / "aros-sdk/tools/disk-check.sh", work, "10")
variant.mkdir(parents=True, exist_ok=True)
original = (module / "m68kemu_memory.c").read_text()
old = "mem = (UBYTE *)AllocMem(M68KEMU_MEM_SIZE, MEMF_CLEAR | MEMF_31BIT);"
new = "mem = (UBYTE *)AllocMem(M68KEMU_MEM_SIZE, MEMF_CLEAR);"
assert original.count(old) == 1
candidate = original.replace(old, new)
path = variant / "m68kemu_memory.c"
path.write_text(candidate)
delta = "".join(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True),
            fromfile="a/rom/m68kemu/m68kemu_memory.c", tofile="b/rom/m68kemu/m68kemu_memory.c"))
patch = campaign / "patches/p1-native-placement.patch"
patch.write_text(delta)
obj = variant / "m68kemu_memory.o"
run(pair / "bin/x86_64-aros-gcc", "-O2", "-fno-pic", "-fno-pie", "-Wa,-mrelax-relocations=no",
    "-DNO_INLINE_STDARG", "-I", module, "-I", module / "Moira", "-I", build / "generated",
    "-I", build / "include", "-std=gnu11", "-c", path, "-o", obj)
objects = [obj if path.stem == "m68kemu_memory" else path
           for path in sorted((build / "objects").glob("*.o"))]
stage = work / "stage-candidate/Libs"
stage.mkdir(parents=True, exist_ok=True)
libraries = ["-Wl,--start-group", "-lstdc++", "-lposixc", "-lstdcio", "-lstdc", "-lautoinit", "-larossupport", "-Wl,--end-group"]
output = stage / "m68kemu.library"
run(pair / "bin/x86_64-aros-g++", "-nostartfiles", "-static", build / "start.o", *objects,
    build / "end.o", *libraries, "-o", output)
probe = work / "stage-clients/C/A1Probe-v2-candidate"
probe_objects = [p for p in objects if p.stem not in ("m68kemu_init", "m68kemu_run")]
run(pair / "bin/x86_64-aros-g++", build / "probe.o", *probe_objects,
    "-static", *libraries, "-o", probe)
identity = dict(patch_sha256=sha(patch), module_sha256=sha(output), probe_sha256=sha(probe),
                reused_objects={str(p.relative_to(build)): sha(p) for p in (build / "objects").glob("*.o")
                                if p.stem != "m68kemu_memory"})
print(json.dumps(identity, indent=2))
