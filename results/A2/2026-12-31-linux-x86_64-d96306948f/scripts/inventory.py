#!/usr/bin/env python3
"""Read-only platform/input/source inventory for A2."""
import json
from pathlib import Path
import platform
import subprocess
from common import *

pair_check()
def readcmd(*args):
    p=subprocess.run(["rtk","proxy",*map(str,args)],capture_output=True,text=True)
    return dict(command=list(map(str,args)),exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
paths=["rom/kernel/kernel.conf","rom/kernel/statmemory.c","rom/kernel/allocpages.c","rom/kernel/mapglobal.c",
    "rom/kernel/unmapglobal.c","arch/all-unix/kernel/allocpages.c","arch/all-unix/kernel/freepages.c",
    "arch/all-unix/kernel/mmakefile.src","arch/all-unix/bootstrap/memory.c","arch/all-unix/bootstrap/kickstart.c",
    "arch/all-hosted/bootstrap/bootstrap.c","arch/all-unix/kernel/kernel_startup.c","rom/exec/memory_nommu.c",
    "arch/all-unix/timer/timer_init.c","rom/timer/getuptime.c","rom/timer/ticks.c",
    "workbench/libs/m68kjit/m68kjit_platform.h","rom/m68kemu/m68kemu_devices.c",
    "workbench/devs/clipboard/clipboard.c","arch/x86_64-pc/kernel/mapglobal.c",
    "arch/x86_64-pc/kernel/unmapglobal.c","arch/aarch64-native/kernel/mapglobal.c",
    "arch/aarch64-native/kernel/unmapglobal.c"]
source={}
for name in paths:
    hashes={r:readcmd("git","-C",SOURCE,"rev-parse",r+":"+name)["stdout"].strip() for r in (REVISION,IMAGE_REVISION)}
    source[name]=dict(sha256=sha(SOURCE/name),blobs=hashes)
existing=json.loads((ROOT/"results/A1/2026-12-31-linux-x86_64-d96306948f/raw/025-build-candidate.json").read_text())
identity=json.loads(existing["stdout"][existing["stdout"].rfind('\n{')+1:])
for name,digest in identity["reused_objects"].items(): assert sha(A1/"build/module"/name)==digest
data=dict(timestamp_utc=utc(),research_revision=readcmd("git","rev-parse","HEAD")["stdout"].strip(),
    a1_evidence_tree=readcmd("git","rev-parse","HEAD:results/A1")["stdout"].strip(),
    host=dict(system=platform.system(),release=platform.release(),machine=platform.machine(),meminfo=Path("/proc/meminfo").read_text()),
    pair=json.loads((PAIR/"pair.json").read_text()),source_revision=REVISION,source_files=source,
    qualified_manifests=[str(p.relative_to(Path.home()/"aros-sdk")) for p in (Path.home()/"aros-sdk").glob("*/**/pair.json")],
    inputs={str(p):sha(p) for p in [PAIR/"pair.json",PAIR/"guest/boot/linux/AROSBootstrap",PAIR/"guest/boot/linux/kernel",
       A1/"stage-baseline/Libs/m68kemu.library",A1/"stage-candidate/Libs/m68kemu.library"]},
    native_memory_policy="Exec accounting only; no uncharged mmap probe",commands=[readcmd("lscpu"),readcmd("df","-B1","/","/mnt/c"),
       readcmd("git","-C",SOURCE,"diff","--exit-code"),readcmd(PAIR/"bin/x86_64-aros-gcc","--version"),
       readcmd("git","-C",Path.home()/"aros-jst-chipset","rev-parse","HEAD")])
print(json.dumps(data,indent=2))
