# Native virtual address reservation with accounted backing

The [revised design](dynamic-guest-address-space.md) supersedes this document's
fixed creation-time capacity and single-window requirement. It specifies
dynamic range growth and contraction, a fallback for adjacent VA collisions,
and an explicitly shared guest address space. This document retains the
original proposal and its underlying native service contracts for reference.

Date: 2027-01-02 UTC. Status: **architectural proposal for review by Jaime Dias**.
The owner accepted the A2 experimental extension and requested this design
study. Authorization for kernel implementation, R2, SDK changes, changes to
other repositories, and upstream PRs remains separate.

## 1. Recommendation and scope

Add an opt-in service for **owned virtual address ranges** to
`kernel.resource`, initially on native x86_64 and AArch64. The service would
manage four distinct contracts:

1. Ownership of an interval in the global virtual address space.
2. Acquisition of backing through accounted TLSF allocations.
3. Mapping and unmapping those pages through the existing MMU mechanisms.
4. Tracking live references that prevent backing from being withdrawn or freed.

TLSF continues to manage native RAM. A reservation consumes virtual address
space and ownership metadata. It creates no RAM MemHeader, adds nothing to
`AvailMem()`, and shares the existing physical budget. Commit obtains backing
before reporting success. The initial scope excludes swap, overcommit,
compaction of live allocations, per-process address spaces, and automatic
commit on page fault.

This can be a generic AROS service. For example, another consumer might need
a data region that grows while its addresses remain stable. The utility and
benefits for such consumers remain hypotheses. Guest addresses, Chip RAM,
hunks, JIT, handles, and guest heap policies belong to the emulator.

For m68kemu, evaluate **one window with densely backed Chip RAM and elastic
Fast RAM**. Accessible bytes can retain `base + guest_address` translation.
Access checks, scans, interfaces, and current assumptions still need review.
Segmented memory remains a viable alternative.

## 2. Accepted evidence and source findings

The research baseline is `bed55f93aa1be098bc5f972a4a21dbe17e36c8d1`.
The inspected AROS revision is `d96306948f915be86de7628784408d8e57e6074c`.
This design study used existing evidence and involved no additional experiments,
builds, or boots.

| Evidence | What it establishes | What remains open |
| --- | --- | --- |
| [A2 native results](../results/A2/2027-01-01-native-elastic-primitives/RESULTS.md) | Four boots per architecture and 140 cycles per target, including 35 with different physical backing. The other page kept its address and contents. | A reservation service, a sparse 4 GiB window, and elastic m68kemu integration. |
| [Snapshots and analysis](../results/A2/2027-01-01-native-elastic-primitives/analysis.json) | Unmapping alone returned no RAM. FreeMem returned 12 KiB blocks, each providing one mapped 4 KiB page. Independent reuse was observed. | Padding and metadata costs in an integrated provider, and hypervisor residency recovery. |
| [Mapping costs](../results/A2/2027-01-01-native-elastic-primitives/cycles.csv) | The first split retained 8 KiB per boot. Later cycles added no retention in the tested region. | Table reclamation across many regions and contexts. |
| [Identified gaps](../results/A2/2027-01-01-native-elastic-primitives/MISSING-CAPABILITIES.md) | MEMF_VIRTUAL did not reserve without RAM. Generic physical translation returned the alias. Exclusive ULONG bounds cannot represent 2^32. | A supported reservation contract and an interface that represents the full logical extent. |
| [Numbered source](../results/A2/2027-01-01-native-elastic-primitives/raw/source-contracts.txt) and [supplement](../results/A2/2027-01-01-native-elastic-primitives/raw/source-supplement.txt) | Exec, kernel and MMU interfaces and implementations, m68kemu's fixed capacity, engine ABI, and DMA paths. | Qualification of all native calls and real hardware. |
| [TLSF contract](../results/A2/2027-01-01-native-elastic-primitives/raw/tlsf-free-contract.txt) | Free uses the entire allocation unit. Aligned allocation callbacks exist. | A qualified public aligned allocation API. Interior pointers cannot be freed. |

Both targets ran standalone AROS in QEMU/TCG. x86_64 used a kernel built from
the pinned revision with experimental filesystem libraries. AArch64 reused
the experimental control reported as `8ccf1f6826`. The critical source blobs
compared identically, while full source, SDK, and binary correspondence remains
unqualified. Observed virtual address widths were 48 and 39 bits, respectively.
Both JITs executed translated code and passed 23 checks per boot in a fully
backed 64 KiB domain. Sparse guest memory was outside that test.

Fabian Schmieder created the original m68kemu. Michele Dipace (kaffeine)
developed compatibility improvements and the JIT. The proposal builds on
their designs and the AROS Development Team's MMU and TLSF work.
[Project provenance](current-architecture.md)

## 3. Minimal organization in AROS

```mermaid
flowchart TD
    C[Generic consumer or m68kemu] --> V[VM service in kernel.resource]
    V --> R[Virtual range ownership]
    V --> B[Accounted backing adapter]
    B --> T[Existing TLSF and Exec memory dispatch]
    V --> M[x86_64 and AArch64 MMU adapters]
    M --> P[Existing page tables and synchronization]
    C --> D[Byte access using stable base plus offset]
    P -. establishes the view .-> D
```

The service handles backing changes and leases. Valid CPU loads and stores
can use the resulting mapping directly. Guest access checks and their
interpreter and JIT costs belong to the consumer.

### 3.1. Establish virtual ownership before creating aliases

The proposed minimum is a **platform-declared virtual address arena**,
initialized before consumers can use it. It must exclude RAM identity
mappings, kernel, bootstrap, firmware, MMIO, and device regions present or
reserved by the platform. The port and boot configuration determine its base
and size.

A global registry of free and reserved intervals grants each window a fixed
base until `Release`. Start with an ordered list that merges adjacent free
intervals. Consider a tree if measured scale warrants it. A short lock protects
reservation and release. AllocMem, waits, IPIs, and I/O take place outside that
lock. Reservation uses descriptors. Page and extent metadata are created as
memory is committed.

All public mapping, unmapping, and protection paths must honor the exclusion,
including `KrnMapGlobal`, `KrnUnmapGlobal`, and the `KrnSetProtection` path.
The guard covers unbacked holes as well as mapped pages. The service's internal
backend verifies ownership before using the existing MMU mechanisms, below
the public vector checks.

A dedicated arena bounds the initial work. Audit bootstrap mappings, internal
mappers, BARs, and any paths that bypass the public vectors before declaring
a range eligible. Conflicting hotplug or future mappings fail explicitly.
Live windows stay in place. A port without an eligible region advertises the
service as unavailable. An apparently unused address is insufficient evidence
of ownership.

AROS retains its shared address space. The handle tracks ownership and
lifetime within that model. Privileged code that can edit tables directly
remains outside this protection contract.

### 3.2. Obtain backing through TLSF

An internal adapter obtains **independent native RAM allocations** through
Exec dispatch and TLSF. It records the original pointer, size, usable pages,
native constraints, and accounting information. Mapping uses those allocation
tokens. Arbitrary caller-supplied physical addresses are outside the interface.

The production option to qualify is internal access to the aligned allocation
already present in `MemHeaderExt` and TLSF, through Exec's existing dispatch and
locking discipline. Applications use the service. Qualification must cover
minimum fragments, boundaries, alignment, and concurrency. The TLSF algorithm
and its MemHeaders retain their current role.

Ordinary allocation with padding and interior alignment provides a fallback
that can be checked against A2. The probe used 12 KiB to obtain one interior
4 KiB page. Account for the entire raw allocation when using this approach.
Larger units can amortize padding. The entire raw unit must be free of aliases
and references before RAM returns to TLSF. Decommit granularity and physical
reclamation granularity can therefore differ.

FreeMem receives the original allocation pointer. The inspected TLSF free
callback identifies the allocation by its header and ignores the supplied
size. It cannot return a fraction of the old 32 MiB block. Ordinary native
allocations and frees continue to determine the physical budget.

Initially qualify the adapter for native RAM pools with known mapping and
physical translation on the two ports. Other driver-managed MemHeaders need
their own guarantees concerning identity and contiguity. A port supplies a
compatible adapter or returns `UNSUPPORTED`.

### 3.3. Candidate interfaces

The names below describe contracts subject to ABI review. The proposed home
is `kernel.conf`, with new versioned vectors, a resource header, and generated
prototypes. Keep slots reserved for other compatibility purposes available.
Existing `MEMF_VIRTUAL` and AllocMem semantics remain in effect.

| Candidate operation | Required contract |
| --- | --- |
| `KrnVMGetCaps` | Return structure version and size, granule, alignment, maximum capacity, backing types, calling context, synchronization requirements, and qualified CPU or DMA profiles. |
| `KrnVMReserveA` | Accept capacity and alignment and return an opaque handle and base without allocating payload. Validate overflow, address canonicity, and conflicts. The service chooses an owned range. |
| `KrnVMCommitA` | Commit an empty aligned interval using service-owned backing. Options include clearing, permissions, and RAM constraints. Report insufficient backing before success. |
| `KrnVMDecommit` | Remove backing from an aligned interval with no active leases. Retain the reservation and its base. Return only after synchronization permits reuse of the backing tokens. |
| `KrnVMPinSpan` and `KrnVMUnpin` | Validate the entire span and retain the object and backing through a lease. CPU mode requires accessible bytes. DMA mode requires the appropriate platform capabilities. A pin cannot commit pages. |
| `KrnVMQuery` | Report virtual capacity, committed bytes, raw backing units, metadata, state, and generation separately. Aliases contribute no additional backing charge. RSS is outside this query. |
| `KrnVMQueryPhysicalRun` | Under a lease, return a status and the longest physically contiguous prefix. Physical address zero is a valid address, so status is separate. Bus addressing remains platform-specific. |
| `KrnVMRelease` | Release an empty window once all leases, transactions, and other references are gone. Return BUSY otherwise. |

Use 64-bit capacities and exclusive bounds, native types for native addresses,
and 32-bit guest addresses. Structures carry `size_of` and version fields.
Reject unsupported requests before changing state. Return distinct statuses
for invalid arguments or ranges, insufficient VA, insufficient RAM, busy,
unsupported operations, and a damaged object.

The initial interface excludes importing arbitrary physical RAM, device
mapping, sharing between objects, replacing live mappings, eviction, and
application callbacks under kernel locks. The consumer obtains dense backing
from the service once for its fixed region. External buffer import would need
a separate ownership, cache, and lifetime contract.

## 4. Lifecycle, failure, and synchronization

An interval can be reserved and empty, committing, committed, being withdrawn,
or quarantined. The handle has a generation and references independent of any
one Task. Backing survives the creating Task while other clients or asynchronous
operations still use it. The owner remains responsible for closing the object.
If cleanup cannot establish safety, quarantine the affected resources and
report the failure.

**Commit.** Validate and serialize the operation, reserve metadata, obtain
backing, clear bytes before exposure, prepare table resources and rollback
before writes, map, complete barriers and shootdown, then publish the committed
state. Consumers defer access until publication. Existing valid pages outside
the interval keep their addresses and contents. Access before the call returns
is outside the contract, since a range of PTEs may become visible incrementally.

**Decommit.** The consumer first brings relevant execution and users to
quiescence and invalidates derived references such as translated code. The
service blocks new pins, refuses withdrawal while pins are live, removes the
aliases, waits for MMU and TLB completion, and returns eligible raw units to
TLSF. The native identity mapping of the donor allocations remains intact.
The decommitted window interval becomes unmapped. The identity restoration
used in A2 was specific to its physically backed control window.

A recoverable failure preserves the previous logical map. The existing mappers
can fail after partial progress, so the service needs preparation, progress
tracking, and rollback. When safe rollback is impossible, report quarantine
and retain VA ownership and every potentially referenced token. A plain
out-of-memory status would incorrectly imply that the old state survived.
Retained table allocations can remain charged after rollback and must be
reported.

Run the first version in a Task context that can wait, with interrupts enabled
and outside contexts in which the port completes shootdown only asynchronously.
Reject an unsuitable context before mutation. Keep the existing raw mapper
contract for drivers. Deferred commit queues are outside the initial scope.

Take the VA registry lock briefly, serialize the object transaction, allocate
through Exec and TLSF outside the PTE spinlock, serialize table writes through
the architecture backend, and perform shootdown without holding a lock another
CPU needs. Waiting for an IPI under Disable or Forbid remains unsafe. x86_64
already documents this constraint and has a PTE lock. AArch64 needs equivalent
serialization and qualification. TLB barriers do not serialize concurrent
table writers.

On AArch64, review descriptor transitions, especially valid-to-valid
replacement and block splitting, to determine where the port requires
break-before-make. Initial payload transitions are limited to committing an
empty page and decommitting a valid page. Publish the new state only after
the backend completes its required transition. A2 in TCG did not qualify
that protocol on hardware.

Start with small pages in elastic regions so withdrawal can avoid allocating
a table to split a large mapping. Consider 2 MiB blocks later. Dense immutable
regions can use a separate policy if the backend meets their contracts.
Reuse the existing page table construction mechanisms.

## 5. Accounting and metadata reclamation

Reserving capacity C allocates ownership metadata. Committing U logical bytes
acquires native allocation tokens with total charge A, which may exceed U
because of alignment and rounding. Report the actual native charge separately
from logical committed bytes.

The adapter should report known allocation sizes and, for qualified TLSF paths,
allocator charges obtained under the appropriate locking. An `AvailMem()`
delta observed while other CPUs allocate cannot be attributed exclusively to
one object. Report unobservable allocator costs as such. Exec remains the
source of RAM and the MemList continues to describe native resources.

Global page tables can serve multiple windows. Track the service arena's page
table budget separately from private backing to avoid double charging shared
tables. Instrument table acquisition, use, and retention in the backends.
Per-object queries should report only costs that can be assigned to that object.

Two policies are available for review:

- Initial policy. Reuse empty tables, account for retention, and cap table
  consumption. Once the cap is reached, reject commits that need more tables.
- Later extension. Reclaim empty tables with a protocol covering walkers,
  references, and TLB completion. x86_64 currently assumes permanent table
  insertion for parts of its lock-free planning, which would require review.

The first policy is the smaller scope, provided the arena is finite, intervals
are reused, and the cap is enforced before consuming metadata. Otherwise small
contexts scattered across many regions could accumulate the 8 KiB per split
observed in A2. Under the initial policy, release returns private backing and
the virtual interval while retained tables remain charged to the native budget.

## 6. Physical translation, buffers, and DMA

The backing registry can translate virtual to physical addresses **within
service-owned regions**. This depends on keeping other mappers out. A universal
page table walker is unnecessary for the initial scope. KrnVirtualToPhysical
could delegate this class of addresses to the registry and retain its legacy
path elsewhere. The new interface gives holes and ranges in preparation an
explicit status. Use a lease to establish lifetime beyond an instantaneous
translation.

Start with the `CPU_SPANS` profile and leases on committed bytes. A future
`DMA_SPANS` profile additionally requires adapting and qualifying CachePreDMA
and CachePostDMA on selected ports, including correct translation, contiguous
physical prefixes, direction and cache operations, alignment, and lifetime.
A physically contiguous prefix can end at the first page of a span that is
contiguous to the CPU.

The caller holds its lease until I/O and the cache protocol are complete.
CachePostDMA alone does not establish hardware completion. CPU physical
addresses still need platform bus translation, and drivers and HIDDs retain
their responsibilities for DMA constraints and masks. Where that chain is
unqualified, use a conventional copy buffer or reject the export.

In m68kemu, validate the full span and tie pins to the existing lifecycle of
IORequests, WaitIO and AbortIO, messages, and context teardown. Guest bytes
remain big-endian and typed structures retain their conversion and shadow
handling. Contiguous aliases address the byte span. Endianness, alignment,
and representation conversion still require their existing contracts.


## 7. Conventional Chip RAM and elastic Fast RAM

The pinned source uses RGN_CHIP and RGN_FAST, a low-memory boundary
`M68KEMU_CHIP_END=0x200000`, vector and library reservations, and exclusions
for CIA, custom registers, and ROM. Preserve these semantics. The low range
includes more than Chip RAM payload. Guest MEMF_CHIP describes a guest
allocation class. Native MEMF_CHIP and physical Amiga DMA requirements are
separate contracts.

| Guest region | Proposed treatment | Invariant |
| --- | --- | --- |
| Vectors, stubs, libraries, and the existing low-memory and Chip RAM region | Obtain dense backing at creation and hold it until the last chipset or context user is gone. | Preserve addresses and capacity. Chip RAM stays committed throughout its lifetime. |
| ROM, readable reserved regions, and stacks | Commit intervals needed for current guest semantics. Initially keep the compatible ROM reservation densely backed. | Previously valid reads remain valid. Stack addresses stay independent of a changing physical RAM limit. |
| Eligible Fast RAM | Choose logical capacity at creation. Commit backing before reporting guest allocation success and withdraw it once whole pages or units are free. | Guest addresses and the native window base stay stable. |
| CIA, custom registers, handles, and excluded regions | Preserve decoding, representation, and existing rules. | MMIO and handle ranges remain excluded from free RAM. |

One window `[G, G+C)` contains the offsets for all regions. Chip RAM can use
conventional native backing separate from the Fast RAM donors and still appear
at `G+chip_offset`. The interpreter and engine can use the same base for both.
Fast RAM can use nonadjacent physical pages. If a Chip RAM consumer requires
dense or physically contiguous backing, honor that requirement or fail the
request.

An existing Chip RAM buffer with shared or misaligned pages or an external
lifetime requires its own import contract. The initial design obtains
service-owned backing at context creation. Where safe composition is unavailable,
the context uses the conventional mode.

A full 4 GiB window cannot fit below 2 GiB. Consumers that still require
31-bit native pointers need a limited-capacity mode with a qualified low
reservation. A larger or higher window needs its own compatibility qualification.

Another option places Chip RAM backing in low physical memory, maps it high
in the CPU window, and exports a conventional low view only to the Chip RAM
consumer. This preserves the bytes and can preserve DMA eligibility where
qualified. It also requires explicit reverse translation because
`host_to_guest` cannot subtract G from every exported pointer. This option is
outside the proposed minimum and remains untested with Rigel. A conventional
CPU view and physical identity are separate consumer contracts. Preserve
chipset semantics and capacity when qualifying either.

### 7.1. Guest heap participation

Native TLSF and the m68kemu Amiga heap are separate allocators. The guest
provider must commit payload, headers, and metadata pages before touching them,
then report success after native accounting. Free-list headers stay resident.
A live byte, required header, or active pin keeps its page backed.

The existing native record of guest allocations can help track lifetime.
Per-page or per-unit tracking is still needed. Audit full-`mem_size` scans,
loaders, segment clearing, pools, stacks shared by Tasks, and free-list
accesses. Traversal must stay within backed pages. Handles and shadows retain
their precedence in the address map.

Guest AvailMem and LARGEST need to distinguish compatible virtual capacity,
free dense Chip RAM, and Fast RAM backing obtainable within the native
budget. Exclude overlapping native pools from double counting. Results remain
advisory under concurrency, and a subsequent AllocMem can fail. The reporting
policy must preserve guest compatibility without promising future allocations
through overcommit.

## 8. Interpreter and JIT address translation

Choose C and G once so changing the physical backing leaves the engine
domain's base, size, and guest offsets stable. Keeping base-plus-offset
translation has the following implications:

- Valid accesses to backed bytes can continue using the same addition without
  a segment pointer lookup.
- Holes within capacity require checking backing in helpers, instruction fetch,
  loads, stores, and native exports. Invalid accesses must preserve defined
  guest behavior and avoid native AROS faults.
- The engine already has per-page flags for callbacks and code. Using them to
  track validity is an integration option whose cost needs measurement.
- Before withdrawing or remapping code, bring the relevant guest CPUs and
  engine execution to quiescence and invalidate the corresponding caches.
  Keep JIT callbacks and context objects outside the kernel service.
- Keep live native buffers pinned until their users have finished.

Compare Fast RAM that grows by extents and withdraws only the free tail with
Fast RAM that can also withdraw interior pages. Tail withdrawal reduces
internal holes and table churn, but a single live high allocation can retain
otherwise free backing. Both modes still need CIA, custom register, and ROM
exclusions and committed-boundary checks. Measure that trade-off before
adopting arbitrary withdrawal.

Commit explicitly during guest AllocMem or loading. A first-access fault handler
that calls AllocMem would introduce reentrancy, fault attribution, locking, and
out-of-memory behavior in a new path. Include the cost of validity checks in a
future benchmark.

For C strictly below 2^32, a fixed window can retain the engine's basic base
and size format with negotiated validity semantics. A full 4 GiB logical space
requires 64-bit exclusive limits for `ctx->mem_size`, endpoints, stacks, and
`M68KEngMap.size/ranges.hi`, with a versioned interface. Guest byte addresses
can stay 32-bit. The mappers' uint32_t lengths can be handled by splitting
requests into chunks under the existing ABI.

Handles, MMIO, and reserved addresses remain outside ordinary RAM. Some guest
programs have additional address restrictions. A2's high-address JIT result
covers its 64 KiB domain. Full m68kemu or Rigel integration at a high G still
requires qualification.

## 9. Components and interfaces affected

Paths refer to the pinned source revision. New file names and ABI details
remain subject to review.

| Component | Proposed change | Existing mechanisms retained |
| --- | --- | --- |
| `rom/kernel/kernel.conf`, resource header, and SDK generation | Add VM contracts, capabilities, statuses, versioning, and descriptors. | Existing vectors and callers. |
| Internal reservation and object module in kernel.resource | Manage the VA arena, ownership registry, transactions, leases, extents, and queries. | Exec synchronization and metadata allocation. |
| Bootstrap, MMU initialization, and native map on each port | Declare an eligible VA region outside boot and device maps and protected from legacy mapping paths. | Native address width configuration and page tables. |
| `rom/exec/memory_nommu.c`, `MemHeaderExt`, and `rom/kernel/tlsf.c` | Qualify the existing aligned callback through an internal accounted adapter, with a private charging query if needed. | MemList, locking, TLSF, and normal free units. |
| x86_64 `arch/x86_64-pc/kernel/{mapglobal,unmapglobal}.c` and protection paths | Add ownership guards, table preparation and lifetime handling, and a restricted synchronous service path. | PTPool, table lock, and shootdown. |
| AArch64 `arch/aarch64-native/kernel/{mapglobal,unmapglobal,mmu}.c` and boot | Add guards, prepare resources before entering critical sections, and qualify SMP serialization and completion. | Walker, descriptors, and barriers. |
| `rom/kernel/virtualtophysical.c` and applicable overrides | Delegate service-owned regions to the service's known translations. | Legacy behavior outside the arena. |
| Exec CachePreDMA and CachePostDMA, and selected driver integration | For the DMA profile, add physical prefixes, cache handling, pins, and explicit failures. | Platform I/O and cache protocol and bus translation. |
| m68kemu memory, intern, runtime, engine, and bridges | Add backing provider, validity, lifetime, endpoint handling, heap and stack integration, scan changes, and span exports. | Guest addresses, Chip and Fast semantics, handles, shadows, and base-plus-offset where valid. |
| m68kjit map, engine, translator, and backends | Negotiate validity and invalidation, and extend sizes where needed. | Base-plus-offset emission and compatible code and cache allocation. |
| Rigel, chipset, and other consumers | Review their contracts first. Add an adapter only if needed and separately authorized. | Current Chip RAM and DMA capacity, addresses, and semantics. |

## 10. Compatibility and maintenance

Consumers explicitly opt into the new service. Legacy AllocMem and FreeMem
retain their allocation behavior and TLSF accounting. Unsupported ports and
consumers that have not negotiated the service keep the current mode. Raw
mapping calls that collide with the protected arena deliberately fail.
Choosing an arena free of legitimate conflicts and testing drivers are part
of delivering the service.

Keep shared logic in the resource and table, cache, and TLB details in the
backends. Capability reporting reflects actual support per target. Version
the documentation, SDK interfaces, diagnostics, and regression coverage
together. The initial scope needs no provider hierarchy, universal VMM, or
daemon.

x86_64 currently relies on tables staying in place during portions of its
planning. Table reclamation would require reviewing walkers and synchronization
on both ports. A retention cap and table reuse have a smaller scope and leave
a measurable memory cost that can limit further growth.

Guest memory interpretation is independent of host byte order. Internal metadata
uses the native ABI. Public persisted or shared structures need a defined
format. Big-endian qualification remains outside this design study. Negotiate
and version any change that affects a still-supported engine ABI prefix.

## 11. Comparison with segmentation

| Property | Owned sparse native window | Software-segmented Fast RAM | Implication for dense Chip RAM with elastic Fast RAM |
| --- | --- | --- | --- |
| Generic AROS service | Requires ownership, commit, and lifetime support. Other applications may benefit, pending evidence. | Basic segmented allocation uses existing native blocks. | Either Fast RAM provider is possible. |
| Live guest address | Stable offset. | Stable guest address while its segment stays in place. | Both preserve guest addresses. |
| Native address calculation | Base plus offset for valid accesses. | Bank, page, or extent lookup plus local offset. | Chip RAM can keep a dense path. Fast RAM follows the chosen provider. |
| Backing validity | Check for holes within the logical capacity. | Lookup can return presence and pointer together. | Both must define invalid guest accesses. |
| CPU span crossing pages | Virtually contiguous if the entire span is backed and pinned. | May require splitting, copying, or a temporary view across segments. | Dense Chip RAM narrows this problem to the relevant Fast RAM paths. |
| DMA | Needs qualified physical translation and continuity or a copy. | A conventional single block can keep its identity path. Cross-segment spans still need splitting or copying. | Evaluate zero-copy per buffer path. |
| Interpreter and JIT | Preserves address addition and adds validity and lifetime checks, with ABI changes as needed. | Changes translation and can affect backend code generation and caches. | Compare costs using the same programs. |
| Failure and concurrency | Needs a global registry, PTE changes, rollback, and shootdown. | Uses fewer global mechanisms. Guest tables and spans still need synchronization. | The window adds AROS work. Segmentation shifts work to the consumer. |
| Accounting | Native backing plus VM, PTE, and JIT metadata. | Native blocks plus software tables, JIT metadata, and copies. | Both can preserve TLSF and release independent allocations. |
| Pressure and fragmentation | Finite global VA. Data pages can be physically noncontiguous. | Avoids a large contiguous VA reservation. Large segments and buffers may face fragmentation and copying. | Dense Chip RAM sets a fixed physical floor. |
| Portability and maintenance | MMU backend per target. A generic contract avoids duplicating reservation logic across applications. | Less MMU dependence and more work in each consumer's interpreter, JIT, and bridges. | Relative maintenance costs remain unmeasured. |

The window offers continuity for existing byte accesses and CPU spans at the
cost of global infrastructure and metadata. Segmentation uses existing system
allocation paths and can incur lookup and copy costs. Keeping Chip RAM fixed
still leaves Fast RAM engine accesses and cross-segment native pointers to
address. The A2 probes did not benchmark either full provider, so performance
remains an open comparison.

## 12. Cost model and engineering estimates

Track the consumer's fixed cost for low memory, Chip RAM, compatible reserved
regions, required stacks, the window object, and initial engine state.
Track variable cost for raw Fast RAM backing units, live headers and pins,
extent metadata, and native or software tables actually needed. Report
retained cache and tables after freeing payload, including caps and allocation
of those costs.

In A2 the first split retained 8 KiB on both targets, and the JIT probe's
executable cache grew from 1 to 2 MiB for a 64 KiB guest view. These are
probe observations. Application benefits and hardware timing remain unmeasured.
The following figures are **arithmetic models**.

| Model for 4 GiB of logical space with 4 KiB pages | Conditional cost |
| --- | --- |
| Flat software array with an 8-byte pointer per page | 8 MiB before payload. |
| 10/10/12 software directory | 8 KiB root plus 8 KiB per populated 4 MiB guest region, excluding other metadata. |
| Current engine flags at one byte per page, assuming an extended ABI | 1 MiB per domain, plus any additional bitmaps. |
| Native leaf tables if each 2 MiB region requires a small-page table | 2,048 tables, or 8 MiB of PTEs. At the current raw allocation of 8 KiB per table, this is 16 MiB plus upper levels. |

Reservation should build none of these leaf tables in advance. On-demand
allocation, table sharing, and large blocks affect the cost. Starting with a
smaller compatible capacity reduces the scope of the audit while retaining
the same reservation and backing separation.

The following are **preliminary engineering estimates** for one engineer
experienced in Exec and MMU work, using existing environments and toolchains.
Ranges include implementation and local review. They exclude new drivers, SDK
promotion, hardware qualification, upstream review time, and unforeseen
dependencies. A small single-target proof covers a narrower contract.

| Future work | Complexity | Estimated engineering days | Main uncertainty |
| --- | --- | --- | --- |
| Finalize contracts, ABI, and arena policy | Medium | 2–4 | Port and consumer constraints. |
| VA registry and mapper and boot exclusions | High | 5–9 | Internal or driver paths that bypass the guard. |
| Aligned, accounted TLSF adapter | Medium | 2–4 | Boundaries and locking of the existing callback. |
| Objects, extents, transactions, pins, and budget | High | 7–12 | Partial failure, recovery, and quarantine. |
| x86_64 backend | Medium to high | 4–7 | Preflight and completion within IPI constraints. |
| AArch64 backend | High | 5–9 | Serialization, cache behavior, and SMP qualification for the service. |
| DMA profile and selected legacy interoperability | High | 4–8 | Drivers, lifetime, and device constraints. |
| Qualification, fault injection, SDK, and documentation | High | 8–14 | Concurrency coverage and long operation sequences. |

The sum is **37–67 engineering days**. The CPU-only profile excluding DMA is
**33–59 engineering days**. These are effort estimates rather than elapsed
calendar commitments. General page table reclamation, swap, and per-process
VM are outside the estimate.

Estimated consumer integration adds **16–31 engineering days**, with high
uncertainty. This comprises heap, provider, and endpoints (5–9 days), engine
validity, invalidation, and ABI (4–8), spans, Chip RAM, and bridges (3–6),
and integration regressions (4–8). Qualification of a full 4 GiB guest space,
all applications, and hardware falls outside this range. Segmentation removes
some AROS work. A comparable estimate depends on defining its backend and
buffer contracts.

## 13. Future qualification and review decisions

Use the existing A2 evidence for private two-page mapping, donor return, and
basic engine execution. Any separately authorized work should test the new
contracts and targeted regressions:

1. Verify reservation without payload allocation, collisions, limits, address
   canonicity, and guards against raw mapping calls. These answer questions
   the A2 control could not test.
2. Verify commit, zeroing, accounted backing, failures at each stage including
   metadata exhaustion, rollback, observable state, and retained charges.
3. Test concurrent leases, BUSY on decommit and release, completion, and
   cross-CPU reuse on both ports. A2 used a single alias mapping caller.
4. Create and destroy many distinct reservations to measure the table cap.
   Repeated reuse of one table covered a different case.
5. Check mapping, protection, BAR, and allocator regressions in the components
   changed. Qualify the new aligned allocation path separately from ordinary
   AllocMem.
6. Before integrating m68kemu and JIT, finalize validity, pins, and ABI. Then
   compare the same workloads and limits across the baseline, window, and
   segmentation, including remapped code, buffers, Chip RAM, Fast RAM, failures,
   and metadata costs.
7. Qualify DMA only with covered devices and paths and verified completion and
   cache behavior. Other clients use copies or conventional buffers.

Owner review covers the generic opt-in service, the dedicated arena or another
reviewed global ownership mechanism, the initial CPU profile, capped retention,
the first m68kemu capacity and compatibility mode, and which comparison would
justify further work on segmentation.

The deliverable ends at design review. The README and proposal are updated
and earlier evidence is preserved. Kernel, TLSF, MMU, m68kemu, JIT, and Rigel
implementation, R2, ABI approval, and upstream PRs remain outside this stage.
