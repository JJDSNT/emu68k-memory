#!/usr/bin/env python3
"""Build the pinned, unchanged m68kemu module with the qualified hosted SDK."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[4]
work = root / ".work/a1-codex"
source = work / "source"
module = source / "rom/m68kemu"
build = work / "build/module"
pair = (Path.home() / "aros-sdk/hosted-x86_64/current").resolve()
def run(*args, **kwargs):
    args = [str(x) for x in args]
    print("COMMAND " + json.dumps(args), flush=True)
    subprocess.run(["rtk", "proxy", *args], check=True, **kwargs)
run("bash", Path.home() / "aros-sdk/tools/disk-check.sh", work, "10")
for path in (build, build / "generated", build / "objects", build / "include",
             work / "stage-baseline/Libs"):
    path.mkdir(parents=True, exist_ok=True)
generator = build / "genmodule"
run("make", "-s", "-C", source / "tools/genmodule", f"TOP={source}",
    f"SRCDIR={source}", f"GENMODULE={generator}", "HOST_CFLAGS=-O2")
for action, destination in (("writefiles", build / "generated"),
                            ("writelibdefs", build / "generated"),
                            ("writeincludes", build / "include")):
    for sub in ("proto", "clib", "defines", "inline"):
        (build / "include" / sub).mkdir(exist_ok=True)
    run(generator, "-c", module / "m68kemu.conf", "-d", destination,
        action, "m68kemu", "library")
flags = ["-O2", "-fno-pic", "-fno-pie", "-Wa,-mrelax-relocations=no",
         "-DNO_INLINE_STDARG", "-I", module, "-I", module / "Moira",
         "-I", build / "generated", "-I", build / "include"]
text = (module / "mmakefile.src").read_text()
objects = []
for variable, compiler, extra, suffix in (
    ("M68KEMU_FILES", "gcc", ["-std=gnu11"], ".c"),
    ("M68KEMU_CXXFILES", "g++", ["-std=gnu++20", "-Wno-narrowing"], ".cpp")):
    names = re.search(variable + r" := \\\n(.*?)\n\n", text, re.S)[1].replace("\\", "").split()
    for name in names:
        output = build / "objects" / (name.replace("/", "_") + ".o")
        run(pair / ("bin/x86_64-aros-" + compiler), *flags, *extra,
            "-c", module / (name + suffix), "-o", output)
        objects.append(output)
for part in ("start", "end"):
    run(pair / "bin/x86_64-aros-gcc", *flags, "-include", "m68kemu_libdefs.h",
        "-c", build / "generated" / f"m68kemu_{part}.c", "-o", build / f"{part}.o")
output = work / "stage-baseline/Libs/m68kemu.library"
run(pair / "bin/x86_64-aros-g++", "-nostartfiles", "-static", build / "start.o",
    *objects, build / "end.o", "-Wl,--start-group", "-lstdc++", "-lposixc",
    "-lstdcio", "-lstdc", "-lautoinit", "-larossupport", "-Wl,--end-group",
    "-o", output)
print(json.dumps(dict(module_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                      module_size_bytes=output.stat().st_size,
                      generator_sha256=hashlib.sha256(generator.read_bytes()).hexdigest(),
                      pair=str(pair)), indent=2))
