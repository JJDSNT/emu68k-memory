# R0 — source-level baseline audit

Date: 2026-12-31. Status: static evidence only. No native or hosted AROS runtime, allocator counters, RSS measurements, or benchmarks were executed in this step.

## Reference revisions

- AROS upstream: [d96306948f915be86de7628784408d8e57e6074c](https://github.com/aros-development-team/AROS/commit/d96306948f915be86de7628784408d8e57e6074c), 31 December 2026, inspected as a source baseline; runtime test baseline will be separately frozen.
- Kaffeine development comparison: [15e74446d80d7adb51dac079f53a82dde0ae94dd](https://github.com/kaffeine1/kaffeine/commit/15e74446d80d7adb51dac079f53a82dde0ae94dd), 30 December 2026, already inspected in current-architecture.md. Do not merge these source states into a single claimed test configuration.

## R0.1 — native accounting and initialization

The upstream [context constructor](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_memory.c#L28-L77) requests 32 MiB in a single native AllocMem call with MEMF_CLEAR and MEMF_31BIT. A separate context structure is allocated. The arena size is the same in the development comparison. This establishes the requested native allocation, not measured physical residency or all context overhead.

The [native AllocMem implementation](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/exec/allocmem.c#L105-L123) uses nommu_AllocMem. The latter [chooses a suitable MemHeader](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/exec/memory_nommu.c#L20-L85) based on flags and available space, then uses either its managed allocator or the ordinary allocator. The ordinary [stdAlloc path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/exec/memory.c#L721-L725) subtracts the size from mh_Free and explicitly clears the block when MEMF_CLEAR is requested. Managed allocator behavior must be qualified independently; do not assume all backends do the same work or that host pages necessarily stay resident.

Additional insight: [MEMF_31BIT](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/compiler/include/exec/memory.h#L90-L117) requests low-address native memory on 64-bit AROS. Thus the arena can compete for a more constrained native resource than total system RAM. If all arena requests consume distinct 32 MiB ranges in a full 2 GiB low-address space, 64 arenas is a theoretical ceiling before any other allocations; it is not an observed context limit (actual usable regions, fragmentation, metadata and other native clients reduce capacity). Do not remove MEMF_31BIT without identifying its existing contracts and testing them.

A named MEMF_VIRTUAL flag in memory.h is not evidence of a reserve/commit API or a virtual memory manager for the guest. Inspect actual dispatch and accounting rather than infer behavior from a flag name.

## R0.2 — guest allocation paths

The upstream [AllocMem/FreeMem bridges](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_thunks.c#L407-L443) call the context heap, not a native allocation per guest request. [AvailMem](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_thunks.c#L1426-L1429) queries the [context heap](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_memory.c#L410-L435); free bytes, largest chunk and nominal capacity are distinct. The initial Fast region has several reserved holes and the root stack is outside its heap, so neither total arena size nor nominal region span equals the largest usable allocation. Check MEMF_TOTAL's semantics in runtime tests; the constructor's available-byte calculation also excludes CIA/custom holes whereas this version's total calculation subtracts ROM size only.

The normal guest free returns space to the context; the [context destruction path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_memory.c#L378-L379) conditionally releases the native arena if devices no longer need it. Auxiliary allocations and deferred lifetime are independent of arena size.

## R0.3 — host–guest data movement already has direct paths

| Interface | Observed bridge | Implication |
| --- | --- | --- |
| DOS Read/Write | [source](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_thunks.c#L3319-L3336) translates a guest buffer address and passes the native view to Read/Write | No additional payload copy in these bridge functions; underlying DOS or device may still copy. |
| Native audio and standard I/O requests | [source](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_devices.c#L146-L165) translates request scalars and the data pointer | A native request can refer to guest-buffer bytes directly; ownership and device lifetime must be preserved. |
| CPU | [Moira path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_moira.cpp#L1266-L1292) reads guest bytes and assembles big-endian words | Direct byte references are independent of host endianness; native scalar representation can differ. |
| JIT | [engine map](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_engine.c#L124-L128) includes base, size and generation | Preserve the current direct-access contract when comparing candidates. |

Do not count these already-direct paths as future copy eliminations. Identify actual copy sites and measure copy bytes separately. Clipboard integration is a native service contract, not evidence that arbitrary native and guest addresses are interchangeable.

Endianness dimension: byte streams can be shared regardless of byte order. Typed scalars, arrays and structures require representation analysis; big-endian alone does not remove pointer-width, alignment, ABI or ownership differences. Page allocation itself is a separate concern. No big-endian host qualification is claimed.

## R0.4 — baseline evidence and measurement plan

| Metric | Source baseline | Runtime evidence |
| --- | --- | --- |
| Requested main arena per new context | 33,554,432 bytes | Pending |
| Native low-address allocation requirement on 64-bit | MEMF_31BIT | Pending actual pool usage |
| Arena startup zeroing | MEMF_CLEAR; ordinary native path explicit clear | Pending timing and backend-specific verification |
| Guest available memory | Context heap, reserved holes and stack | Pending actual free/largest/total values |
| Native accounting after guest releases | Guest heap is reused; main arena remains allocated | Pending counters |
| Native accounting after teardown | Conditional native arena release | Pending lifecycle runs |
| Native bridge copies | Some paths already pass direct views | Pending per-path counts, bytes and timings |

Recommended first runtime campaign (not executed): use unmodified source at a recorded exact revision, x86_64 hosted, Moira without chipset first, then repeat with JIT and chipset as separate configurations. One minimal context, then controlled 1/2/5/10-context scenarios where native capacity permits. Record native AvailMem for general and low-address pools, guest AvailMem (free/largest/total by memory type), working set/RSS where observable and interpretable, and per-context allocator/engine/optional chipset overhead. Record before, after create, after guest allocate and touch, after guest free, after teardown. Repeat enough to distinguish noise and background tasks, record failures and environmental limits. Compare guest code that allocates without touching and with touching; avoid equating OS RSS with the native pool's accounting. Use the existing allocation tests as contract fixtures, and add original minimal instrumented workloads only after selecting a reproducible environment.

## Conclusion

The fixed native allocation and low-address constraint are confirmed in both source baselines. Direct buffers are already partly present. This strengthens the rationale to investigate efficiency and integration, while making the actual comparison more precise. H1 requires runtime accounting and demand observations; H2-H4 still require qualification. No alternative selected and no performance or compatibility claim made.
