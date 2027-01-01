#!/usr/bin/env python3
"""Original synthetic utility/transform/fragmentation guests; no external assets."""
from common import WORK,CAMPAIGN,sha
from guest_asm import Asm
import json

out=WORK/"stage/Fixtures"; rows=[]
for name,size,count in (("utility",4096,1),("transform256k",262144,1),("transform4m",4194304,1),("fragment8m",2097152,4)):
    s=Asm(); s.exec(); s.w(0x9bcd); s.w(0x99cc) # clear A5 (DOS), A4 (file)
    def value(offset,n): s.w(0x23fc); s.l(n); s.ref("state",offset)
    def pause(phase,live):
        value(8,live)
        if live: value(12,size*count)
        s.exec()
        for offset,flags in ((32,0),(36,1<<17),(40,1<<19)):
            s.imm(1,flags); s.jsr(216); s.store(0,"state",offset)
        value(0,phase); s.w(0x2039); s.ref("state",4); s.jsr(318)
    def allocate(i):
        s.exec(); s.imm(0,size); s.imm(1,4|65536); s.jsr(198); s.store(0,"state",16+4*i)
        s.w(0x4a80); s.branch(0x6700,"fail")
    def free(i):
        s.exec(); s.w(0x2279); s.ref("state",16+4*i); s.w(0x2009); s.branch(0x6700,f"skip{len(s.code)}")
        label=s.branches[-1][1]; s.imm(0,size); s.jsr(210); value(16+4*i,0); s.label(label)
    def touch(i):
        s.w(0x2079); s.ref("state",16+4*i); s.imm(2,size//4)
        loop=f"touch{len(s.code)}"; s.label(loop)
        s.w(0x20fc); s.l(0x11223344); s.w(0x5382); s.branch(0x6600,loop)
    pause(1,0)
    for i in range(count): allocate(i)
    pause(2,size*count)
    for i in range(count): touch(i)
    if name=="utility":
        s.open_dos(); s.w(0x200d); s.branch(0x6700,"fail")
        for mode,command in ((1006,48),(1005,42)):
            s.lea("filename",0); s.w(0x2208); s.imm(2,mode); s.w(0x2c4d); s.jsr(30); s.w(0x2840)
            s.w(0x4a80); s.branch(0x6700,"fail")
            s.w(0x220c); s.w(0x2439); s.ref("state",16); s.imm(3,size); s.jsr(command)
            s.w(0x2e00); s.w(0x220c); s.jsr(36); s.w(0x99cc)
            s.cmp(7,size); s.branch(0x6600,"fail")
        s.lea("filename",0); s.w(0x2208); s.jsr(72); s.close_dos(); s.w(0x9bcd)
    pause(3,size*count)
    for i in range(0,count,2): free(i)
    pause(4,size*(count//2))
    for i in range(0,count,2): allocate(i); touch(i)
    pause(5,size*count)
    for i in range(count): free(i)
    pause(6,0); s.ret(42)
    s.label("fail")
    s.w(0x200c); s.branch(0x6700,"nofile"); s.w(0x2c4d); s.w(0x220c); s.jsr(36)
    s.label("nofile"); s.w(0x200d); s.branch(0x6700,"nodos"); s.close_dos()
    s.label("nodos")
    for i in range(count): free(i)
    value(0,99); s.ret(20)
    s.data("dos",b"dos.library\0"); s.data("filename",b"RAM:a2-utility\0"); s.data("state",bytes(48))
    image=s.finish(); path=out/("demand-"+name); path.write_bytes(image)
    rows.append(dict(name=name,size=size,count=count,state=s.labels["state"],sha256=sha(path),hunk_bytes=len(image)))
(out/"demand-index.json").write_text(json.dumps(rows,indent=2)+"\n")
(CAMPAIGN/"scripts/demand_generated.h").write_text("/* Generated original fixture metadata. */\nstatic const struct Fixture { const char *name; ULONG size,count,state; } fixtures[]={\n"+
    "".join('{"%s",%d,%d,%d},\n'%(r['name'],r['size'],r['count'],r['state']) for r in rows)+"};\n")
print(json.dumps(rows,indent=2))
