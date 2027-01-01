#!/usr/bin/env python3
"""Additional read-only direct-buffer and map-bound citations."""
from common import *
for name,start,end in (("rom/m68kemu/m68kemu_thunks.c",3318,3337),("rom/m68kemu/m68kemu_offsets.h",320,339)):
    path=SOURCE/name; print(name,"revision",REVISION,"sha256",sha(path))
    for n,line in enumerate(path.read_text().splitlines(),1):
        if start<=n<=end: print(f"{n}: {line}")
