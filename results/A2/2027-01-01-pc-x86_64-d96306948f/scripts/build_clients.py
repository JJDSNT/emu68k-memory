#!/usr/bin/env python3
from common import *
import time
guard()
stage=WORK/'clients/C'; stage.mkdir(parents=True,exist_ok=True)
sdk=WORK/'build/bin/pc-x86_64-smp/AROS/Developer'
flags=['--sysroot',sdk,'-O2','-m64','-mcmodel=large','-mno-red-zone','-mno-ms-bitfields','-static']
start=json.loads((WORK/'build-start.json').read_text())['wall']
outputs=[]
for name,compiler,path in [('A2Native','gcc',CAMPAIGN/'scripts/native_capability.c'),('A2PowerOff','gcc',SOURCE/'workbench/c/Shutdown.c'),('smpmmap','gcc',SOURCE/'developer/debug/test/smp/smpmmap.c'),('A2NativeCpp','g++',CAMPAIGN/'scripts/native_cpp.cpp')]:
    remain=3600-(time.time()-start); assert remain>0,'Build budget exhausted'
    output=stage/name
    command(WORK/'toolchain'/('x86_64-aros-'+compiler),*flags,path,'-o',output,timeout=min(120,remain))
    outputs.append(dict(name=name,sha256=sha(output),source=str(path),source_sha256=sha(path)))
print(json.dumps(dict(sdk_config_sha256=sha(sdk/'include/aros/config.h'),outputs=outputs),indent=2))
