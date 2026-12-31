#!/usr/bin/env python3
"""Original 68000 guests; explicit big-endian hunk encoding and relocations."""
from pathlib import Path
import struct

output = Path(__file__).resolve().parents[4] / ".work/a1-codex/stage-clients/Fixtures"
output.mkdir(parents=True, exist_ok=True)
def be32(n): return struct.pack(">I", n)
def make(size, flags):
    code = bytearray()
    fixups = []
    def word(v): code.extend(struct.pack(">H", v & 0xffff))
    def long(v): code.extend(be32(v))
    def imm(reg, v): word(0x203c | (reg << 9)); long(v)
    def jsr(lvo): word(0x4eae); word(-lvo)
    def target(offset): fixups.append((len(code), offset)); long(0)
    def query():
        # Free, largest and total for Chip then Fast, stored in guest data.
        for i, req in enumerate((2, 2 | (1 << 17), 2 | (1 << 19),
                                 4, 4 | (1 << 17), 4 | (1 << 19))):
            imm(1, req); jsr(216)
            word(0x23c0); target(16 + i * 4)   # MOVE.L D0,<absolute>
    def pause(phase):
        query()
        word(0x23fc); long(phase); target(0)
        word(0x2039); target(8); jsr(318)    # Wait(native allocated signal mask)
    word(0x2c78); word(4)                    # MOVEA.L 4.W,A6
    pause(1)
    imm(0, size); imm(1, flags); jsr(198)     # AllocMem
    word(0x2440)                            # MOVEA.L D0,A2
    word(0x23c0); target(4)
    word(0x4a80)                            # TST.L D0
    word(0x6700); failure_branch = len(code); word(0)
    pause(2)
    word(0x204a)                            # MOVEA.L A2,A0
    imm(2, (size - 1) // 4096)
    loop = len(code)
    word(0x10bc); word(0xa5)                 # MOVE.B #$a5,(A0)
    word(0xd1fc); long(4096)                 # ADDA.L #4096,A0
    word(0x51ca); word(loop - len(code))     # DBF D2,loop (displacement word PC)
    word(0x204a); word(0xd1fc); long(size - 1)
    word(0x10bc); word(0x5a)
    pause(3)
    word(0x224a); imm(0, size); jsr(210)     # FreeMem(A1,D0)
    pause(4)
    word(0x702a); word(0x4e75)
    failure = len(code)
    word(0x23fc); long(99); target(0)
    word(0x7014); word(0x4e75)
    struct.pack_into(">h", code, failure_branch, failure - failure_branch)
    while len(code) % 4: word(0x4e71)
    data_offset = len(code)
    code.extend(bytes(40))
    relocations = []
    for position, offset in fixups:
        struct.pack_into(">I", code, position, data_offset + offset)
        relocations.append(position)
    n = len(code) // 4
    image = b"".join(map(be32, (1011, 0, 1, 0, 0, n, 1001, n))) + code
    image += b"".join(map(be32, (1004, len(relocations), 0, *relocations, 0, 1010)))
    name = f"phases-{size}-{flags}"
    (output / name).write_bytes(image)
    print(f"{name}: {len(image)} bytes; guest data offset={data_offset}; relocations={len(relocations)}")
    return name, data_offset
descriptions = [make(size, flags) for size, flags in (
    (4096, 2), (4096, 4), (262144, 2), (262144, 4), (1048576, 2), (4194304, 4))]
(output / "index.txt").write_text("\n".join(f"{name} {offset}" for name, offset in descriptions) + "\n")
