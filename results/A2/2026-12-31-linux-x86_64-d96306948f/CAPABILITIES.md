# Native memory capability qualification

Conclusion: the selected hosted x86_64 configuration supports ordinary,
accounted, contiguous allocations and whole-allocation recovery. No supported
contract was established here for a separately reserved stable view with
incremental backing charged to the same enforceable Exec budget. That
progression stops before reservation; no mapping/accounting subsystem was added.

Evidence: [discovery and hashes](raw/001-inventory.json), [numbered source
excerpts and revision blobs](raw/021-source-evidence.json), [pilot](raw/capability-pilot-guest.txt),
[repeat boot](raw/capability-repeat-guest.txt), [original probe](scripts/capability.c),
[derived allocation table](MEASUREMENTS.md). Source revision is
`d96306948f915be86de7628784408d8e57e6074c`; image/SDK revision is
`d02e9b6ff6995d89244e7621ce4c677b41a05307`. Blob identities in the raw record
make the source/image differences inspectable, without qualifying the whole
mixed system. Runtime conclusions apply only to this selected pair and probe.

| Target | Stable reservation separate from backing | Incremental accounted backing in reserved view | Contiguous native view | Reclamation | Lifecycle/accounting | Qualification |
| --- | --- | --- | --- | --- | --- | --- |
| Hosted x86_64, selected Unix pair | UNAVAILABLE in audited supported contract | UNAVAILABLE in audited supported contract | PASS within each ordinary allocation; sparse common view unavailable | PASS whole owned allocations and independent blocks; selective common-view recovery unavailable | PASS ordinary Exec ANY/31BIT; page allocator counters NA | Partial PASS; elastic primitive progression NOT RUN because prerequisite unavailable |
| Hosted AArch64 | BLOCKED: no qualified runtime/pair | BLOCKED | BLOCKED | BLOCKED | Source-only common hosted path is insufficient qualification | BLOCKED |
| Native x86_64 | BLOCKED: no qualified runtime/pair | BLOCKED; physical mapping API alone insufficient | BLOCKED | BLOCKED | MMU source inspected, not executed | BLOCKED |
| Native AArch64 | BLOCKED: candidate SDK explicitly unqualified, no qualified image | BLOCKED; physical mapping API alone insufficient | BLOCKED | BLOCKED | MMU source inspected, not executed | BLOCKED |

UNAVAILABLE describes the bounded source-supported capability conclusion;
BLOCKED describes a missing experimental environment. Neither means an
impossibility theorem about future AROS ports or interfaces.

## What the API/source establishes

`rom/exec/allocmem.c:47–64, 119–125` documents ordinary pool allocation and
MemChunk alignment/rounding. `rom/exec/memory_nommu.c:22–95` filters physical
requirements, walks MemHeaders and uses each allocator; this is budgeted memory,
not an independently owned virtual reservation. `compiler/include/exec/memory.h`
defines MEMF_VIRTUAL, but the flag's name does not create the missing reserve,
back, release and reestablish contract in this selected path. AllocAbs operates
on available owned pool storage, and is not a reservation without backing.

`arch/all-unix/kernel/allocpages.c:35–148` wraps host anonymous mmap, rounds
length to a host page, and gives only a preferred address. Its API does not
establish an Exec MemHeader debit or ownership of a persistent reservation.
The corresponding FreePages unmaps that host allocation. No such pages were
obtained by the probe. Mapping outside native accounting would not demonstrate
memory efficiency. `arch/all-unix/kernel/mmakefile.src` selects AllocPages and
FreePages; the generic `rom/kernel/mapglobal.c` fallback returns zero.

The public MapGlobal contract maps a physical region, can replace existing
mappings, and does not confer ownership or debit a common resource budget.
Native x86_64 and AArch64 have architecture implementations. On x86_64, the
documented partial failure, asynchronous TLB cases and persistent page-table
costs require explicit handling in any future experiment. These are source
facts and obligations, not runtime passes or reasons to map unowned pages.

`rom/kernel/statmemory.c` returns FALSE when its MMU/page-stat prerequisites
are absent. The hosted probe observed FALSE, all output sentinels unchanged;
page-size/free/total counters are therefore NA. Host getpagesize returned 4096;
that is host granularity, not a successful AROS page-budget measurement.

## What actually ran

Five pilot and 30 repeat cycles per condition, for six size/flag combinations:
4096, 65536 and 1048576 bytes, with CLEAR and either ANY or 31BIT. This is
30 pilot + 180 definitive ordinary allocation/free cycles, plus 5 + 30 tests
of two independent 65536-byte blocks. All checks passed. Initialization,
page-stride/terminal markers, stable owned byte view and native ANY/low recovery
were verified. Repeat-boot native and low drift were zero in every check.
The charged drop for these aligned requests equals requested bytes in the
isolated samples; this does not establish zero allocator/global metadata cost.
ANY allocations were actually high; 31BIT allocations were actually low.

The independent-block test releases B and checks live A, then releases A. It
does not demonstrate adjacent allocations, one reserved address range or
reestablishment at a reserved address. Repeated ordinary address reuse does
not grant ownership after free. No stale pointer is dereferenced. Only CLEAR
initialization on ordinary allocations was tested.

Latency medians are in [capability.csv](capability.csv). They are descriptive
single-boot repeated measurements with calibrated host clock, not independent
boot confidence intervals. The 20,000 clock reads show ~100 ns positive steps
despite nominal 1 ns resolution; short FreeMem timings approach that quantum.
Distinct page-budget/mapping metadata costs are NA, since no such supported
operation ran. No deliberate exhaustion or concurrent mapping was attempted;
allocation failure/pressure behavior and synchronization remain source-only.

Native ANY includes the low pool; the two counters overlap and must not be
summed. Host RSS is a sampled whole-process observation with PID/role, not
an Exec charge or per-allocation residency measurement. Virtual range,
charged ordinary bytes, physical backing and resident bytes are different.

## Smallest missing capability and next falsifier

A suitable native contract must own a stable virtual range independently,
obtain backing from an enforceable budget, attach/release/reestablish owned
pages without changing other live addresses, and account mapping metadata and
failure rollback. Selected hosted mmap alone supplies none of that combined
proof. The smallest feasible next research step is to qualify an already
implemented target's ownership/accounting contract with its maintainers and
obtain an owner-approved qualified runtime, then run two modest backed spans,
selective release/reestablish, adjacent-view checks and complete counter
reconciliation. Failure of ownership, budget restoration, byte identity or
remaining live-pointer stability falsifies the sparse-view candidate on that
contract. Adding a general reservation/accounting subsystem is outside A2.
