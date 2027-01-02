# Page-table ownership and portability audit

Source revision `d96306948f915be86de7628784408d8e57e6074c`.
The source mirror is shallow. This audit can identify the contract in the
pinned revision and its consequences. It cannot date its introduction or
infer intent from earlier history.

## What the PC kernel does

| Path | Contract visible in the pinned implementation |
| --- | --- |
| `arch/x86_64-pc/kernel/mmu.c` and `arch/all-pc/kernel/smp.c` | Boot constructs and installs a shared hierarchy. The AP startup path receives the boot root. Boot allocation has different provenance from runtime Exec allocation. |
| `arch/x86_64-pc/kernel/mapglobal.c`, `pt_needed` and the preallocated pool | The source explicitly relies on tables being added and never freed. Preflight reads the live hierarchy without the table lock, and the pool allocates with normal Exec constraints before entering the supervisor window. The pool remembers the original donor for unused tables. An installed padded table survives after the pool metadata disappears, so its aligned pointer is insufficient to recover the original donor. |
| `map_global`, `core_UnmapGlobal` and `core_ProtPage` | Writes use the shared table lock. Leaf clears and large-page splitting preserve neighboring mappings. Unmap does not detach empty ancestors. |
| `core_FlushOwnTLB`, `core_FlushOtherCPUTLB`, `arch/all-pc/kernel/kernel_ipi.c` | Reload local CR3 while privileged. Return to the caller's interrupt state and use the native IPI call on other CPUs. The ordinary mapper can use an asynchronous path when a synchronous call is unsafe. The table lock cannot stay held during a synchronous wait. |

Retention is an explicit **current implementation invariant**. It makes
lockless preflight and the loss of donor provenance permissible. The pinned
source supplies no general empty-table reclamation service. The experiment
tests whether the hardware and the existing invalidation mechanism permit a
different invariant in a controlled ownership domain.

## A3.5 boundary

The previously guarded PML4 slot starts absent. Public map, unmap and
protection paths already reject overlaps in the fixture. A single private
registry lock covers preflight, table mutations, shootdown and destructive
cleanup in that slot. All three descendant levels there originate from
the exact-aligned Exec allocation path, so the table address is the donor.
Boot tables, large global mappings and unrelated runtime tables remain on
the original path. This avoids adding per-table owner records.

Clear a leaf, then inspect its descendants and ancestors from the same
virtual path under the native page-table lock. Detach an empty child before
its parent. Presence tests prevent a nonempty sibling from being detached.
After releasing the write lock, reload local CR3, restore the interrupt
state and wait for the native IPI rendezvous before freeing detached pages.
Private calls require a task context with interrupts enabled. This is
specific to the selected nonglobal mapping setup and the CPUs participating
in the test. It gives no authority to free arbitrary tables or to recycle
storage following an asynchronous shootdown.

The preallocation failure injection stops after one donor has been acquired.
The partial map injection lets the mapper install one parent and then fail
its next table request. The controlled post-leaf failure exercises a third
rollback point. All three use the regular rollback cleanup. These cases
cover a one-page transaction, including allocated-but-uninstalled and
installed-but-empty tables. True exhaustion during an arbitrary public
multi-page map, asynchronous callers, CPU hotplug and task-exit accounting
remain outside the fixture.

## AArch64 comparison from source

The pinned `arch/aarch64-native/kernel/mmu.c` uses a 4 KiB granule and a
TTBR0-derived root, with VA width from TCR_EL1. It splits block descriptors,
uses padded Exec allocations for tables, explicitly retains emptied tables,
and uses `dsb ishst`, `tlbi vmalle1is`, `dsb ish` and `isb` in its commit
path. Its walker and mutation code differ from the PC locked mapper and can
return early on partial map failure. The experiment does not establish an
AArch64 mutation-lock or break-before-make contract.

| Candidate common mechanism | Requires per-port design and qualification |
| --- | --- |
| Exact aligned TLSF placement and ordinary Exec accounting; handling of debug flags and eligible MemHeaders. | Table granule, root and descriptor interpretation, physical address derivation and table memory attributes. |
| Scope/ownership rules, retirement lifecycle, allocating outside mutation windows, and release only after the port's quiescence contract. | Detach and invalidate order, descriptor replacement rules, synchronization with software and hardware walkers, CPU participation and page-table visibility. |
| Failure injection and accounting probes, mixed lifetimes and address stability checks. | Native MMU failure and SMP behavior, low-memory limits, and benchmark execution. |

General AROS users of sparse global mappings could benefit from the same
aligned Exec mechanism and ownership/retirement contract. Extending
recovery beyond one private slot requires explicit table provenance for
runtime allocations, a synchronized or pinned preflight, and a retirement
rule for callers that cannot wait synchronously. Keeping every table avoids
these lifetime costs but retains its storage. An owned recyclable table
cache could bound allocator traffic if measurements warrant it, at the
cost of reserving some physical capacity and tracking ownership.
