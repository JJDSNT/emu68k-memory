#!/usr/bin/env python3
"""Compile only original A2 clients; reuse frozen A1 emulator objects read-only."""
import argparse
import json
from common import *

p=argparse.ArgumentParser(); p.add_argument("client",choices=("capability","timing","clipboard","demand")); a=p.parse_args()
pair_check(); disk()
s=CAMPAIGN/"scripts"; module=SOURCE/"rom/m68kemu"; old=A1/"build/module"
flags=["-O2","-fno-pic","-fno-pie","-Wa,-mrelax-relocations=no","-DNO_INLINE_STDARG","-I",s]
source=s/(a.client+".c"); obj=WORK/"build"/(a.client+".o")
if a.client!="capability": flags += ["-I",module,"-I",old/"include","-I",old/"generated"]
run(PAIR/"bin/x86_64-aros-gcc",*flags,"-c",source,"-o",obj)
if a.client=="capability":
    output=WORK/"stage/C/A2capability"
    run(PAIR/"bin/x86_64-aros-gcc",obj,"-o",output)
    print(json.dumps(dict(path=str(output),sha256=sha(output)),indent=2))
else:
    for arm in ("baseline","candidate"):
        objects=[p for p in sorted((old/"objects").glob("*.o")) if p.stem not in ("m68kemu_init","m68kemu_run")]
        if arm=="candidate": objects=[A1/"build/candidate/m68kemu_memory.o" if p.stem=="m68kemu_memory" else p for p in objects]
        output=WORK/"stage/C"/("A2"+a.client+"-"+arm)
        run(PAIR/"bin/x86_64-aros-g++",obj,*objects,"-static","-Wl,--start-group","-lstdc++","-lposixc","-lstdcio","-lstdc","-lautoinit","-larossupport","-Wl,--end-group","-o",output)
        print(json.dumps(dict(arm=arm,path=str(output),sha256=sha(output)),indent=2))
