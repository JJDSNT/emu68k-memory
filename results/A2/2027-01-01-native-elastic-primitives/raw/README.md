# Evidence schema and run map

All times UTC2027-01-01. Command captures use a2-command-v1: exact argv/cwd,
start, timeout, exit, elapsed_ns, original stdout/stderr; literal home prefix
redacted. No row or failed attempt discarded. Serial text normalizes line endings
when decoded; raw source/build/patch context whitespace is retained.

| IDs | Meaning |
| --- | --- |
| inventory.json / source-contracts.txt | Existing native inputs before any new build, numbered pinned source facts |
|001/002 | Original C clients and serial-adapted upstream JIT fixture, PC/AArch64 |
|003 | Only missing PC m68kjit module; bounded full log also retained |
|004/006 | Prepared native AArch64/PC volumes; one base per fixture, COW per run |
|005/007 | Primary AArch64/PC native boots |
|008–011 | Fixed independent replicas, PC/AArch64 each |
|012/013 | Distinct-backing diagnostic compilation/preparation, PC/AArch64 |
|014/015 | Fourth/final native replacement boots, PC/AArch64 |
| source-supplement.txt / tlsf-free-contract.txt | API/JIT/DMA/whole-native-allocation source facts; not runtime claims |

Each target/run has manifest, serial, QEMU stderr and lifecycle. Manifest pins
native boot inputs, prepared base, runner and exact QEMU configuration. Lifecycle
records why the runner stops independently of scientific verdict. target-clients/
volume JSONs record code/binary/library and startup hashes. Replacement bases
and clients are distinct, not overwritten primary artifacts.

E_SNAPSHOT fields free/low are bytes from AvailMem, overlapping scopes. Phases
separate physical window charge, first-use table allocation, donors, association,
unmap, payload free, reallocation/reback, identity restoration and final teardown.
E_RESULT records pointer addresses, known identity donor addresses, marker/
cross-page checks, retained bytes and operation ticks. E_REPLACEMENT records the
old-page reuse witness and different new donor. E_FLAG and E_4G record the exact
AllocMem flag path, not an inferred global absence of virtual memory.

Each boot has5pilot+30repeat cycles. First three boots reuse physical B after
free; the fourth forces different backing. Eight boots total,280 cycles. No
whole-window sparse ownership, DMA or unmapped load is hidden behind a PASS.
The JIT fixture independently runs fully backed64KiB, emits actual native span,
23check results and translated/cache counters. It is not the full m68kemu.

NA remains missing/unqualified, never zero. In particular physical residency,
full4GiB provider cost, arbitrary SMP table-edit races and elastic interpreter/
JIT behavior were not measured. First8KiB retained table cost is explicitly a
negative recovery result even though later-cycle drift is zero.
