#!/usr/bin/env python3
"""Original stage-logged clipboard transactions; all failure paths clean up."""
from common import *
from guest_asm import Asm
import struct

text=b"A2 native clipboard\n"
payload=b"FORM"+struct.pack(">I",12+len(text)+(len(text)%2))+b"FTXTCHRS"+struct.pack(">I",len(text))+text
if len(text)%2: payload+=b"\0"
descriptions=[]
for mode in ("sync","async"):
    s=Asm(); s.exec()
    s.w(0x247c); s.l(0); s.w(0x267c); s.l(0); s.imm(5,0); s.imm(7,20)
    def field(offset,value,word=False):
        s.w(0x357c if word else 0x257c); (s.w if word else s.l)(value); s.w(offset)
    def data(label): s.lea(label,0); s.w(0x2548); s.w(40)
    def snap(index):
        s.imm(6,index+1); s.store(6,"meta")
        s.store(0,"records",index*20)
        s.imm(6,0); s.w(0x1c2a); s.w(31); s.store(6,"records",index*20+4)
        for offset,pos in ((32,8),(44,12),(48,16)):
            s.w(0x2c2a); s.w(offset); s.store(6,"records",index*20+pos)
    def check_status(): s.w(0x4a80); s.branch(0x6600,"cleanup")
    def io(index):
        s.w(0x224a)
        if mode=="sync": s.jsr(456)
        else: s.jsr(462); s.w(0x224a); s.jsr(474)
        snap(index); check_status()
    s.jsr(666); s.w(0x2640); s.store(0,"meta",4); s.w(0x4a80); s.branch(0x6700,"cleanup")
    s.w(0x204b); s.imm(0,52); s.jsr(654); s.w(0x2440); s.store(0,"meta",8); s.w(0x4a80); s.branch(0x6700,"cleanup")
    s.lea("device",0); s.w(0x224a); s.imm(0,1); s.imm(1,0); s.jsr(444); snap(0); check_status(); s.imm(5,1)
    field(28,3,True); field(36,len(payload)); field(44,0); field(48,0); data("payload"); io(1)
    field(28,4,True); field(36,0); field(40,0); io(2)
    field(28,2,True); field(36,len(payload)); field(44,0); field(48,0); data("buffer"); io(3)
    s.w(0x202a); s.w(32); s.cmp(0,len(payload)); s.branch(0x6600,"cleanup")
    field(36,1); data("drain"); io(4); s.w(0x202a); s.w(32); s.cmp(0,0); s.branch(0x6600,"cleanup")
    s.lea("payload",0); s.lea("buffer",1); s.imm(2,len(payload)-1); s.label("compare")
    s.w(0xb308); s.branch(0x6600,"cleanup"); s.dbf(2,"compare"); s.imm(7,42)
    s.label("cleanup"); s.exec(); s.w(0x4a85); s.branch(0x6700,"no_close"); s.w(0x224a); s.jsr(450)
    s.label("no_close"); s.w(0x200a); s.w(0x4a80); s.branch(0x6700,"no_request"); s.w(0x204a); s.jsr(660)
    s.label("no_request"); s.w(0x200b); s.w(0x4a80); s.branch(0x6700,"end"); s.w(0x204b); s.jsr(672)
    s.label("end"); s.store(7,"meta",12); s.w(0x2007); s.w(0x4e75)
    s.data("device",b"clipboard.device\0"); s.data("payload",payload); s.data("buffer",bytes(len(payload))); s.data("drain",bytes(2))
    s.data("meta",bytes(16)); s.data("records",bytes(5*20))
    blob=s.finish(); (WORK/"stage/Fixtures"/("clip-"+mode)).write_bytes(blob)
    descriptions.append((mode,s.labels["meta"],s.labels["records"],s.labels["buffer"]))
header="static const UBYTE a2_clip_payload[]={"+",".join(map(str,payload))+"};\n"
header+="static const struct {const char *name; ULONG meta,records,buffer;} a2_clip_cases[]={\n"
for mode,meta,records,buffer in descriptions: header+='{"clip-%s",%d,%d,%d},\n'%(mode,meta,records,buffer)
header+="};\n"
(CAMPAIGN/"scripts/clip_generated.h").write_text(header)
print(json.dumps(dict(payload_hex=payload.hex(),cases=descriptions),indent=2))
