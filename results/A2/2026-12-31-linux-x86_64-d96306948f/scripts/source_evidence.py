#!/usr/bin/env python3
"""Read-only selected-source excerpts with line numbers and both revision blobs."""
from common import *
import subprocess
paths={
"rom/exec/allocmem.c":[(37,70),(95,137)],
"rom/exec/memory_nommu.c":[(20,95),(335,420)],
"compiler/include/exec/memory.h":[(65,120)],
"rom/kernel/mapglobal.c":[(16,90)],"rom/kernel/unmapglobal.c":[(15,90)],
"rom/kernel/statmemory.c":[(15,180)],
"arch/all-unix/kernel/allocpages.c":[(1,180)],"arch/all-unix/kernel/freepages.c":[(1,140)],
"arch/all-unix/kernel/mmakefile.src":[(1,180)],
"arch/x86_64-pc/kernel/mapglobal.c":[(1,180)],"arch/x86_64-pc/kernel/unmapglobal.c":[(1,160)],
"arch/aarch64-native/kernel/mapglobal.c":[(1,180)],"arch/aarch64-native/kernel/unmapglobal.c":[(1,160)],
"arch/all-unix/timer/timer_init.c":[(1,180)],"rom/timer/getuptime.c":[(15,95)],"rom/timer/ticks.c":[(1,140)],
"workbench/libs/m68kjit/m68kjit_platform.h":[(1,180)],
"compiler/include/devices/clipboard.h":[(35,75)],"compiler/include/exec/io.h":[(25,65)],
"rom/m68kemu/m68kemu_devices.c":[(40,90),(143,185),(230,241)],
"workbench/devs/clipboard/clipboard.c":[(230,245),(538,552),(610,642),(1175,1188),(1220,1227)],
"rom/m68kemu/m68kemu_intern.h":[(34,75),(740,875)],"rom/m68kemu/m68kemu_memory.c":[(30,115),(350,385)],
"arch/all-unix/bootstrap/kickstart.c":[(107,177)],
}
print("SOURCE_REVISION",REVISION,"IMAGE_REVISION",IMAGE_REVISION)
for name,ranges in paths.items():
    path=SOURCE/name; print("\nFILE",name,"SHA256",sha(path))
    for revision in (REVISION,IMAGE_REVISION):
        p=subprocess.run(["rtk","proxy","git","-C",str(SOURCE),"rev-parse",revision+":"+name],capture_output=True,text=True)
        print("BLOB",revision,p.returncode,p.stdout.strip())
    lines=path.read_text(errors="replace").splitlines()
    for start,end in ranges:
        print("RANGE",start,end)
        for n in range(start,min(end,len(lines))+1): print(f"{n}: {lines[n-1]}")
print("\nHOSTLIB public interface")
for path in sorted(SOURCE.rglob("hostlib.conf")):
    print(path.relative_to(SOURCE),sha(path)); print(path.read_text())
print("\nExisting environment references (read-only)")
for p in (Path.home()/"aros-sdk/raspi-aarch64/2026-12-24-8ccf1f6826-gcc16.2/README.md",):
    if p.exists(): print(public(str(p)),sha(p),p.read_text())
for args in (("git","-C",str(Path.home()/"aros-jst-chipset"),"log","-1","--format=%H %cI %s"),):
    p=subprocess.run(["rtk","proxy",*args],text=True,capture_output=True); print(args,p.returncode,p.stdout,p.stderr)
