# What is missing, and at which layer

This is a bounded finding for the pinned sources and exact native instances,
not a claim that paging is fundamentally impossible on AROS or these CPUs.
[Numbered source](raw/source-contracts.txt), [JIT/public API/DMA supplement](raw/source-supplement.txt),
[TLSF free contract](raw/tlsf-free-contract.txt), [experimental rows](cycles.csv).

| Capability | Existing evidence | Needed for a sparse native window | Nature of limit |
| --- | --- | --- | --- |
| Global virtual interval ownership independent of physical allocation | Not identified in public Exec/kernel interfaces; AllocMem MEMF_VIRTUAL charges RAM;4 GiB requests fail; PosixC mmap entry commented; VMM AllocVMem source returns NULL | A supported collision-free reserve/release contract in the shared native address space, with width/overlap/range/lifetime validation | Missing AROS service/policy, not insufficient measured VA width |
| Accounted backing | AllocMem donors charge native pools; FreeMem and actual independent reuse recover them on both targets | Can initially use independent native blocks; efficient aligned/page-granular backing and exact metadata costs need qualification | Already available at ordinary-block granularity; no evidence that a whole new physical allocator is required |
| Hardware association/disassociation | Nonidentity adjacent views, shrink, reback and distinct physical replacement PASS | Supported range owner plus rollback/cleanup for partial failures; preserve matching cache attributes and native page permissions | Mapping primitives exist; complete provider/lifecycle contract does not |
| Reclaim payload | Unmap alone returns0; FreeMem after unmap returns12KiB backing blocks | Track which native allocation owns each mapped payload; never free a live alias or partially free an indivisible allocation | Ownership/lifetime rule; not a hardware inability to release RAM |
| Reclaim mapping metadata |8 KiB retained at first split in each boot,0later cycle drift; used tables are retained in source | Reuse/bound table costs or add safe table reclamation if full recovery is required | Current implementation policy/cost, not a page-table architecture requirement |
| Alias-aware physical translation and DMA | KrnVirtualToPhysical returns window, not donor; AArch64 CachePreDMA uses it and keeps requested length | Correct translation/contiguous-physical-prefix and pinning contract for aliased spans, or explicit scatter/gather/bounce path | Current native interoperability gap; no DMA transfer was attempted |
| SMP mapping completion | PC normal user calls have the documented synchronous path; Disable/supervisor paths can be asynchronous. AArch64 source broadcasts TLB invalidation/barriers | Require a safe calling context and complete quiescence before returning backing; qualify concurrent descriptor edits/rollback, especially AArch64 | Current API/context/synchronization limits; four visible CPUs are not concurrent-map proof |
| Fault-based demand commit | NOT RUN | Only needed if selecting fault-driven rather than explicit allocation-time commitment; guest-fault attribution, budget/OOM rules and handler safety | An optional design branch, not a necessary premise of elasticity |
| Current m68kemu provider | Fixed32MiB AllocMem, direct base+offset helpers; ULONG mem_size; whole-span validity checks | Allocation/backing policy, page/extent liveness, defined hole behavior, pinned native spans, loader/stack/metadata integration | Emulator implementation/interface, not guest numeric-address instability imposed by the CPUs |
| Full4GiB logical extent | Native VA widths48/39 observed; guest addresses are32bit |64-bit capacity/exclusive endpoints and overflow audit; versioned engine ABI change; preserve reserved addresses and handle namespace | Representation/API limit: ULONG cannot hold2^32;32-bit guest address space itself includes reservations |

The generic page API is not interchangeable with the active TLSF allocator:
earlier native page-size-only statistics were unavailable. This extension did
not call KrnAllocPages or migrate MemHeaders. Hardware mapping plus ordinary
accounted native blocks already establishes the backing primitive used here;
generic page API initialization is not a prerequisite to pretend solved and
not proof of absent MMU hardware.

An existing32MiB arena cannot simply shed arbitrary pages by calling FreeMem
on an interior pointer or a shorter length. TLSF's tlsf_freemem ignores its
size parameter and calls tlsf_freevec on the allocation's header. The entire
allocation is the ownership unit. Our successful release therefore uses
separate donor allocations, restoring the separate window before freeing it.
No invalid partial free was tried. This is why changing only an allocation
flag or calling unmap on the original arena does not implement elasticity.

TLSF also exposes mhe_AllocAligned/mhe_AllocVecAligned callbacks and an aligned
allocation implementation. That capability is not fundamentally missing inside
the allocator. Public Exec's MorphOS AllocMemAligned/AllocPooledAligned slots
are skipped in this revision, and this campaign did not bypass Exec locking/
dispatch to call MemHeader callbacks directly. Efficient exposed alignment and
its concurrency/accounting contract therefore remain source-backed possibilities
to qualify, not a measured absence of all aligned allocation machinery.

The current engine snapshots map base/size at domain creation and rejects a
changed base/size at run. Generation updates alter ranges, not a mutable capacity
or arbitrary sparse backing map. Its byte-per 4 KiB page flags mark host callback/
translated-code properties, not a complete committed-page ownership bitmap.
Up to16callback ranges are not a general solution for arbitrarily scattered
holes. Existing m68kemu helpers check capacity and then dereference base+offset;
a hole inside capacity needs defined guest behavior instead of a native fault.
Code remapping/reuse also needs engine invalidation between runs.

No CPU architectural blocker to representing a4GiB logical guest map was observed.
This is narrower than proving an owned4GiB sparse mapping: no supported owner
was available, so that experiment stopped at its prerequisite. A segmented map
can avoid a full native window using software translation, but its compatibility
and performance are unmeasured. AROS's single shared address space is a constraint
on global coordination, not a mathematical requirement to allocate4GiB physical
RAM for every 32-bit guest.

Map/unmap lengths are uint32_t. An exact4GiB operation cannot be passed as one
length (it would wrap to0); bounded chunked calls can cover such an owned range.
This by itself does not require a widened kernel mapping ABI. The emulator's
capacity and exclusive-end fields, unlike guest byte addresses, must be able to
represent2^32. A range owner must also coordinate with boot/driver/MMIO mappings;
an application-private lock over an unused-looking high address is insufficient.
