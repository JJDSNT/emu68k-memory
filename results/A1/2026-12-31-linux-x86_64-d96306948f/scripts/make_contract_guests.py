#!/usr/bin/env python3
"""Original small 68000 programs for related tasks, CPU/stack, file and clipboard."""
from collections import defaultdict
from pathlib import Path
import json
import struct

out = Path(__file__).resolve().parents[4] / ".work/a1-codex/stage-clients/Fixtures"
out.mkdir(parents=True, exist_ok=True)
class Section:
    def __init__(self): self.code=bytearray(); self.labels={}; self.refs=[]; self.branches=[]
    def w(self, n): self.code.extend(struct.pack(">H", n & 65535))
    def l(self, n): self.code.extend(struct.pack(">I", n & 0xffffffff))
    def label(self, name): self.labels[name]=len(self.code)
    def ref(self, name, section=0): self.refs.append((len(self.code), section, name)); self.l(0)
    def imm(self, reg, n): self.w(0x203c | reg << 9); self.l(n)
    def jsr(self, lvo): self.w(0x4eae); self.w(-lvo)
    def lea(self, name, reg, section=0): self.w(0x41f9 | reg << 9); self.ref(name, section)
    def store(self, reg, name): self.w(0x23c0 | reg); self.ref(name)
    def branch(self, opcode, name): self.w(opcode); self.branches.append((len(self.code),name)); self.w(0)
    def ret(self, n): self.imm(0,n); self.w(0x4e75)
    def data(self, name, data):
        if len(self.code)%2: self.code.append(0)
        self.label(name); self.code.extend(data)
    def exec(self): self.w(0x2c78); self.w(4)
    def open_dos(self):
        self.exec(); self.lea("dos",1); self.imm(0,0); self.jsr(552); self.w(0x2a40)
    def close_dos(self): self.exec(); self.w(0x224d); self.jsr(414)
    def check_d0(self,n): self.w(0x0c80); self.l(n); self.branch(0x6600,"fail")
    def file_write(self, buffer, filename, size):
        self.open_dos(); self.lea(filename,0); self.w(0x2208); self.imm(2,1006)
        self.w(0x2c4d); self.jsr(30); self.w(0x2840); self.w(0x2200)
        self.lea(buffer,0); self.w(0x2408); self.imm(3,size); self.jsr(48); self.check_d0(size)
        self.w(0x220c); self.jsr(36); self.close_dos()
def save(name, sections):
    for s in sections:
        while len(s.code)%4: s.code.append(0)
        for pos,label in s.branches: struct.pack_into(">h", s.code,pos,s.labels[label]-pos)
        for pos,target,label in s.refs: struct.pack_into(">I",s.code,pos,sections[target].labels[label])
    words=[1011,0,len(sections),0,len(sections)-1,*[len(s.code)//4 for s in sections]]
    image=b"".join(struct.pack(">I",v) for v in words)
    for s in sections:
        image+=struct.pack(">II",1001,len(s.code)//4)+s.code
        if s.refs:
            image+=struct.pack(">I",1004)
            groups=defaultdict(list)
            for pos,target,_ in s.refs: groups[target].append(pos)
            for target,positions in sorted(groups.items()):
                image+=b"".join(struct.pack(">I",v) for v in [len(positions),target,*positions])
            image+=struct.pack(">I",0)
        image+=struct.pack(">I",1010)
    (out/name).write_bytes(image)
    print(name, len(image), "bytes")
    return sections[0].labels

# Parent and a genuine CreateProc guest child share the same guest allocation.
p,c=Section(),Section()
p.w(0x41fa); p.w(0xfffa); p.w(0x2610); p.w(0x4290) # unlink next hunk, retain its BPTR in D3
p.exec(); p.imm(0,64); p.imm(1,4); p.jsr(198); p.w(0x2440); p.store(0,"shared")
p.w(0x93c9); p.jsr(294); p.store(0,"parent")
p.open_dos(); p.lea("childname",0); p.w(0x2208); p.imm(2,0); p.imm(4,8192)
p.w(0x2c4d); p.jsr(138); p.exec(); p.imm(0,1<<15); p.jsr(318)
p.w(0x2012); p.store(0,"observed"); p.check_d0(0x11223344)
p.w(0x224a); p.imm(0,64); p.jsr(210); p.close_dos(); p.ret(42)
p.label("fail"); p.ret(20)
for label,data in (("shared",bytes(4)),("parent",bytes(4)),("observed",bytes(4)),
                   ("dos",b"dos.library\0"),("childname",b"A1 related child\0")): p.data(label,data)
c.exec(); c.w(0x2479); c.ref("shared"); c.w(0x24bc); c.l(0x11223344)
c.w(0x2279); c.ref("parent"); c.imm(0,1<<15); c.jsr(324)
c.open_dos(); c.w(0x2c4d); c.imm(1,10); c.jsr(198); c.close_dos(); c.ret(0)
labels=save("related",[p,c])

s=Section(); s.w(0x2f3c); s.l(0x12345678); s.w(0x241f)
s.w(0x0c82); s.l(0x12345678); s.branch(0x6600,"fail")
s.imm(0,0); s.imm(1,65535); s.label("loop"); s.w(0xd081); s.w(0x51c9)
position=len(s.code); s.w(s.labels["loop"]-position); s.w(0x4e75)
s.label("fail"); s.ret(20); save("cpu-stack",[s])

wire=bytes((i*37+11)%256 for i in range(256))
s=Section(); s.file_write("wire","filename",len(wire)); s.ret(42)
s.label("fail"); s.ret(20)
for label,data in (("dos",b"dos.library\0"),("filename",b"RAM:a1-wire\0"),("wire",wire)): s.data(label,data)
save("file-io",[s])

# Use clipboard unit 1; do not touch the user's conventional unit 0.
text=b"A1 native placement\n"
clip=b"FORM"+struct.pack(">I",4+8+len(text)+(len(text)%2))+b"FTXTCHRS"+struct.pack(">I",len(text))+text
if len(text)%2: clip+=b"\0"
s=Section(); s.exec(); s.jsr(666); s.w(0x2640); s.w(0x204b); s.imm(0,52); s.jsr(654); s.w(0x2440)
s.lea("device",0); s.w(0x224a); s.imm(0,1); s.imm(1,0); s.jsr(444)
s.w(0x4a80); s.branch(0x6600,"unavailable")
def io_field(offset,value,word=False):
    s.w(0x357c if word else 0x257c)
    (s.w if word else s.l)(value); s.w(offset)
def io_data(label): s.lea(label,0); s.w(0x2548); s.w(40)
def async_io(): s.w(0x224a); s.jsr(462); s.w(0x224a); s.jsr(474); s.check_d0(0)
io_field(28,3,True); io_field(36,len(clip)); io_data("payload"); async_io()
io_field(28,4,True); s.w(0x224a); s.jsr(456); s.check_d0(0)
io_field(28,2,True); io_field(44,0); io_field(48,0); io_field(36,len(clip)); io_data("buffer"); async_io()
s.w(0x202a); s.w(32); s.check_d0(len(clip))
# One more byte read drains the transaction; actual should be zero.
io_field(36,1); io_data("drain"); async_io(); s.w(0x202a); s.w(32); s.check_d0(0)
s.w(0x224a); s.jsr(450); s.w(0x204a); s.jsr(660); s.w(0x204b); s.jsr(672)
s.file_write("buffer","filename",len(clip)); s.ret(42)
s.label("unavailable"); s.ret(77)
s.label("fail"); s.ret(20)
for label,data in (("device",b"clipboard.device\0"),("dos",b"dos.library\0"),
                   ("filename",b"RAM:a1-clip\0"),("payload",clip),("buffer",bytes(len(clip))),("drain",bytes(2))): s.data(label,data)
save("clipboard",[s])

# Supported timer.device async completion without audio or an external device.
s=Section(); s.exec(); s.jsr(666); s.w(0x2640); s.w(0x204b); s.imm(0,40); s.jsr(654); s.w(0x2440)
s.lea("device",0); s.w(0x224a); s.imm(0,0); s.imm(1,0); s.jsr(444); s.check_d0(0)
io_field(28,9,True); io_field(32,0); io_field(36,20000); async_io()
s.w(0x224a); s.jsr(450); s.w(0x204a); s.jsr(660); s.w(0x204b); s.jsr(672); s.ret(42)
s.label("fail"); s.ret(20); s.data("device",b"timer.device\0"); save("async-timer",[s])

# Sixteen allocate/free cycles in one genuine guest, checking reuse and free bytes.
s=Section(); s.exec(); s.imm(1,4); s.jsr(216); s.w(0x2800)
s.w(0x267c); s.l(0); s.imm(3,15); s.label("reuse")
s.imm(0,4096); s.imm(1,4); s.jsr(198); s.w(0x4a80); s.branch(0x6700,"fail")
s.w(0x2440); s.w(0x240b); s.w(0x4a82); s.branch(0x6700,"remember")
s.w(0xb5cb); s.branch(0x6600,"fail"); s.label("remember"); s.w(0x264a)
s.w(0x224a); s.imm(0,4096); s.jsr(210); s.w(0x51cb)
position=len(s.code); s.w(s.labels["reuse"]-position)
s.imm(1,4); s.jsr(216); s.w(0xb084); s.branch(0x6600,"fail"); s.ret(42)
s.label("fail"); s.ret(20); save("heap-reuse",[s])
(out/"contracts.json").write_text(json.dumps(dict(related_observed_offset=labels["observed"],
    file_expected_hex=wire.hex(), clipboard_expected_hex=clip.hex()),indent=2)+"\n")
# Native comparison inputs are generated by the same original byte definitions.
generated=out.parent/"contracts_expected.h"
generated.write_text("#define RELATED_OBSERVED_OFFSET %d\n"%labels["observed"]+
    "static const unsigned char wire_expected[]={"+",".join(map(str,wire))+"};\n"+
    "static const unsigned char clip_expected[]={"+",".join(map(str,clip))+"};\n")
