#!/usr/bin/env python3
from common import *
from guest_asm import Asm

out=WORK/"stage/Fixtures"
s=Asm(); s.ret(42); (out/"minimal").write_bytes(s.finish())
s=Asm(); s.imm(2,15); s.label("outer"); s.imm(0,0); s.imm(1,65535)
s.label("inner"); s.w(0xd081); s.dbf(1,"inner"); s.dbf(2,"outer"); s.w(0x4e75)
(out/"cpu").write_bytes(s.finish())
s=Asm(); s.open_dos(); s.w(0x2c4d); s.imm(1,0); s.jsr(462); s.imm(2,19999)
s.label("calls"); s.jsr(132); s.dbf(2,"calls"); s.cmp(0,0); s.branch(0x6600,"fail")
s.close_dos(); s.ret(42); s.label("fail"); s.ret(20); s.data("dos",b"dos.library\0")
(out/"service").write_bytes(s.finish())
print(json.dumps({p.name:sha(p) for p in out.iterdir() if p.name in ("minimal","cpu","service")},indent=2))
