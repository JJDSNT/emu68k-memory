"""Original A2 68000/hunk fixture builder, adapted from original A1 fixtures."""
import struct
from collections import defaultdict

class Asm:
    def __init__(self): self.code=bytearray(); self.labels={}; self.refs=[]; self.branches=[]
    def w(self,v): self.code.extend(struct.pack(">H",v&65535))
    def l(self,v): self.code.extend(struct.pack(">I",v&0xffffffff))
    def label(self,n): self.labels[n]=len(self.code)
    def ref(self,n,offset=0): self.refs.append((len(self.code),n,offset)); self.l(0)
    def imm(self,r,v): self.w(0x203c|r<<9); self.l(v)
    def jsr(self,lvo): self.w(0x4eae); self.w(-lvo)
    def lea(self,n,r,offset=0): self.w(0x41f9|r<<9); self.ref(n,offset)
    def store(self,r,n,offset=0): self.w(0x23c0|r); self.ref(n,offset)
    def branch(self,op,n): self.w(op); self.branches.append((len(self.code),n)); self.w(0)
    def ret(self,n): self.imm(0,n); self.w(0x4e75)
    def data(self,n,value):
        if len(self.code)%2: self.code.append(0)
        self.label(n); self.code.extend(value)
    def exec(self): self.w(0x2c78); self.w(4)
    def open_dos(self): self.exec(); self.lea("dos",1); self.imm(0,0); self.jsr(552); self.w(0x2a40)
    def close_dos(self): self.exec(); self.w(0x224d); self.jsr(414)
    def cmp(self,r,value): self.w(0x0c80|r); self.l(value)
    def dbf(self,r,label):
        self.w(0x51c8|r); position=len(self.code); self.w(self.labels[label]-position)
    def finish(self):
        while len(self.code)%4: self.code.append(0)
        for position,label in self.branches: struct.pack_into(">h",self.code,position,self.labels[label]-position)
        for position,label,offset in self.refs: struct.pack_into(">I",self.code,position,self.labels[label]+offset)
        n=len(self.code)//4
        image=b"".join(struct.pack(">I",v) for v in (1011,0,1,0,0,n,1001,n))+self.code
        if self.refs: image+=b"".join(struct.pack(">I",v) for v in (1004,len(self.refs),0,*[p for p,_,_ in self.refs],0))
        return image+struct.pack(">I",1010)
