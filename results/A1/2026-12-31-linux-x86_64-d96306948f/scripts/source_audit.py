#!/usr/bin/env python3
"""Freeze source citations and compare relevant image-source blob identities."""
import hashlib
import json
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parents[4]
source=root/".work/a1-codex/source"
selected="d96306948f915be86de7628784408d8e57e6074c"
image="d02e9b6ff6995d89244e7621ce4c677b41a05307"
windows={
 "rom/m68kemu/m68kemu_memory.c": [(42,56),(411,438)],
 "rom/m68kemu/m68kemu_devices.c": [(74,85),(1046,1052)],
 "rom/exec/memory_nommu.c": [(20,45),(322,350)],
 "arch/all-hosted/bootstrap/bootstrap.c": [(47,50),(304,325)],
 "arch/all-unix/bootstrap/kickstart.c": [(95,117),(169,176)],
 "arch/all-unix/bootstrap/memory.c": [(108,122)],
 "arch/all-unix/kernel/kernel_startup.c": [(231,247)],
 "arch/all-unix/kernel/allocpages.c": [(61,82),(108,118)],
 "arch/all-unix/kernel/freepages.c": [(13,30)],
 "rom/kernel/allocpages.c": [(1,17)],
 "rom/kernel/mapglobal.c": [(1,15)],
 "arch/x86_64-pc/kernel/mapglobal.c": [(1,20)],
 "arch/x86_64-pc/kernel/unmapglobal.c": [(1,20)],
 "arch/aarch64-native/kernel/mapglobal.c": [(1,20)],
 "arch/aarch64-native/kernel/unmapglobal.c": [(1,20)],
 "workbench/libs/m68kjit/m68kjit_platform.h": [(14,22)]}
result=dict(selected_source=selected,image_source=image,files={})
for name,ranges in windows.items():
    data=(source/name).read_bytes(); lines=data.decode(errors="replace").splitlines()
    blobs={}
    for revision in (image,selected):
        p=subprocess.run(["rtk","proxy","git","-C",str(source),"rev-parse",revision+":"+name],capture_output=True,text=True)
        blobs[revision]=p.stdout.strip() if p.returncode==0 else None
    result["files"][name]=dict(sha256=hashlib.sha256(data).hexdigest(),git_blobs=blobs,
        excerpts=[dict(first_line=a,last_line=min(b,len(lines)),text="\n".join(lines[a-1:b])) for a,b in ranges])
print(json.dumps(result,indent=2))
