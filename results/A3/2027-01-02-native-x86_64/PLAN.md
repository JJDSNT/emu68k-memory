# A3 native x86_64 preregistration

Date 2027-01-02 UTC. Research baseline eb931bc2507d558d4de1b43693fd38c1d135e801.
Native OS source d96306948f915be86de7628784408d8e57e6074c. Reuse the registered
Codex-owned A2 PC SMP workspace and its compiler, SDK, native multiboot modules
and read-only prepared FAT volume. QEMU 8.2.2 TCG, i440fx, two CPUs, 768 MiB,
existing low/high RAM split. Compare the pinned unmodified kernel with an
experimental kernel using the same other boot inputs and probe. Keep original
boot inputs, images, and earlier published evidence immutable.

The experiment uses a private build-local vector and a bounded range registry
in the x86_64 mapper files. Bootstrap and native platform writers must leave
the selected PML4 region unused and the first request must verify the live
slot is empty. Guard legacy map/unmap/protection paths against this region.
The fixture owns and accounts for ordinary TLSF allocations via Exec, with
padding for page alignment. Reuse the mapper locks and synchronous shootdown.
No public SDK contract, DMA, fault-driven paging, m68kemu, or JIT changes.
Static registry limits are experimental, and table retention remains visible.

| Gate | Planned evidence |
| --- | --- |
| A3.1 | Multiple simultaneous differently sized reservations, including a request above native RAM capacity, without payload allocation. Verify unchanged native free bytes, nonoverlap, and legacy map/unmap rejection. |
| A3.2 | Map sparse pages incrementally, check initialized bytes and native accounting, unmap and return complete TLSF blocks. Distinguish table retention from payload return. |
| A3.3 | Grow in place, force an adjacent conflict, acquire a separate extent, and trim once trailing pages are empty. Require unchanged addresses and markers in existing mappings and reuse of released VA. |
| A3.4 | Compare identical conventional AllocMem/FreeMem workloads on both kernels. Record CPU clock observations, reservation/commit costs, largest free native block, range fragmentation, serialized concurrent access and recovery. Finite QEMU/TCG observations cannot qualify hardware latency or unrestricted concurrency. |

Before builds and boots apply the central disk guard with the existing 10 GiB
workspace cap. No full OS or toolchain build. Allow up to 20 minutes for the
changed PC kernel target and probe, 2 build jobs, one VM at a time, up to six
300-second boots. Preserve gate failures and stop dependent tests where ownership
or restoration is uncertain. A4, R2, R3 and upstream publication are outside
this campaign. Publish A3 evidence and review the result before any next stage.
