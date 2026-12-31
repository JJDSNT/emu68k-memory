#!/usr/bin/env python3
"""Compile one identical observer and link both placement policies."""
import hashlib
import argparse
from pathlib import Path
import subprocess
import sys

scripts=Path(__file__).resolve().parent
root=Path(__file__).resolve().parents[4]
work=root/".work/a1-codex"
module=work/"source/rom/m68kemu"
build=work/"build/module"
pair=(Path.home()/"aros-sdk/hosted-x86_64/current").resolve()
parser=argparse.ArgumentParser()
parser.add_argument("--legacy",action="store_true",help="reconstruct original five-case observer from research commit c66ad93")
args=parser.parse_args()
def run(*args):
    print("COMMAND",*map(str,args),flush=True)
    subprocess.run(["rtk","proxy",*map(str,args)],check=True)
run("bash",Path.home()/"aros-sdk/tools/disk-check.sh",work,"10")
run(sys.executable,scripts/"make_contract_guests.py")
obj=build/"contracts.o"
source=scripts/"contracts.c"
if args.legacy:
    source=build/"contracts-v1.c"
    old=subprocess.check_output(["rtk","proxy","git","-C",str(root),"show",
        "c66ad93:results/A1/2026-12-31-linux-x86_64-d96306948f/scripts/contracts.c"])
    source.write_bytes(old)
run(pair/"bin/x86_64-aros-gcc","-O2","-fno-pic","-fno-pie","-Wa,-mrelax-relocations=no",
    "-DNO_INLINE_STDARG","-I",module,"-I",build/"include","-I",build/"generated",
    "-I",work/"stage-clients","-I",scripts,"-c",source,"-o",obj)
for arm in ("baseline","candidate"):
    objects=[(work/"build/candidate/m68kemu_memory.o") if arm=="candidate" and p.stem=="m68kemu_memory" else p
             for p in sorted((build/"objects").glob("*.o")) if p.stem not in ("m68kemu_init","m68kemu_run")]
    output=work/"stage-clients/C"/(f"A1Contracts-{arm}" if args.legacy else f"A1Contracts-v2-{arm}")
    run(pair/"bin/x86_64-aros-g++",obj,*objects,"-static","-Wl,--start-group","-lstdc++","-lposixc",
        "-lstdcio","-lstdc","-lautoinit","-larossupport","-Wl,--end-group","-o",output)
    print(arm+"_sha256="+hashlib.sha256(output.read_bytes()).hexdigest())
