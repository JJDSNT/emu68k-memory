# Dynamic guest address space and shared execution

Status for owner review, 2027-01-02 UTC. This revision supersedes the
creation-time capacity and single-window requirement of the previous proposal.
Its native backing, MMU, accounting, and DMA contracts remain the design
baseline where applicable. This is a source and design review using the
accepted A2 results. Experimental implementation requires separate approval.
[Previous proposal](native-virtual-memory-proposal.md) · [A2 results](../results/A2/2027-01-01-native-elastic-primitives/RESULTS.md)

## Recommendation

Start with a dense conventional Chip RAM region and acquire Fast RAM ranges
as the guest needs them. Try to extend the primary native window in place.
When native address space next to it is occupied, add another native extent at
an eligible guest address. Keep both the guest address and native address of
each live allocation stable. Use direct base-plus-offset translation in the
primary window and fall back to extent translation where needed.

Separate the lifetime of the guest address space from the lifetime of an
execution context. Related guest tasks can explicitly attach to one address
space and share its heap, memory map, and backing. Independent launches keep
separate spaces by default.

## What grows and what limits it

| Quantity | Meaning | Growth and shrink |
| --- | --- | --- |
| Architectural address domain | Guest byte addresses and their interpretation in the selected CPU and compatibility profile. A 32-bit profile has the exclusive upper bound 2^32. | Fixed by the profile. Exclude vectors, ROM, devices, handles, and other reserved ranges from the set available for ordinary RAM. A smaller address decode or a compatibility restriction applies where required. |
| Acquired guest RAM ranges | Guest address intervals the provider owns for publishing Chip or Fast RAM. Track intervals, not just a high-water address. | Acquire eligible intervals on demand. Return empty intervals to the guest address map when the guest memory structures and live references permit. |
| Reserved native VA | Exact address intervals registered by the AROS range owner. | Extend, trim, or acquire/release additional extents. Reservations consume VA and metadata in proportion to actual ranges, independent of payload backing. |
| Committed backing | Actual native RAM allocations and metadata charged through Exec and TLSF. | Commit before guest allocation succeeds. Decommit and free whole eligible backing units after users and mappings are gone. |

The initial extent follows the actual bootstrapping layout, loader, stack,
and heap requirements. Grow by the aligned request and any bounded batching
justified by measured mapping costs. Any spare reserved tail is a reclaimable
policy choice, subject to VA pressure and visible in accounting. Apply the
same principle to retaining committed empty pages. The 32 MiB arena and a
reserved 4 GiB window are both outside this proposal's capacity policy.

Capacity is constrained by the guest profile, available eligible guest ranges,
native VA, physical backing, fragmentation, and any real native budget.
Report which constraint stopped growth. An implementation limit on extent
size or count requires an architectural or measured reason. An operation can
still fail when a single requested span cannot be assembled safely.

## Growth, contraction, and collisions

**Extend without moving.** A small extension to the proposed kernel resource
would grow a reservation at its existing end, or report that the adjacent VA
is unavailable. The service verifies ownership, alignment, platform boundaries,
overflow, and collision under the same registry lock used by competing
reservations. The consumer can enlarge the legal guest interval only if the
corresponding guest offsets are also free and compatible. A larger virtual
reservation alone leaves the interval uncommitted.

**Add an extent when either side blocks extension.** If adjacent native VA is
occupied but guest offsets are available, map new backing through a second
reservation and give that extent a separate translation base. If adjacent
guest addresses are reserved, select another legal guest range. Existing
guest and native pointers keep their addresses in both cases. Avoid moving
live backing or silently switching the meaning of any existing pointer.

**Commit transactionally.** Prepare the guest heap update, VA reservation,
backing, and map metadata before publishing an allocation. Charge actual RAM
through Exec and TLSF and satisfy the requested clear semantics. An ordinary
failure should undo the new reservation and backing where safe. Report
retained page tables separately. The A2 proposal's quarantine policy applies
if partial mapping cannot be reversed safely.

**Shrink in two steps.** Freed pages may lose backing once the entire release
unit is idle. A live byte, necessary guest free-list header, code reference,
pin, or chipset user keeps the relevant unit alive. Return an empty tail or
whole extent to the VA owner only after removing guest RAM declarations and
allocation metadata that still refer to it, completing the unmap and TLB
synchronization, and retiring any cached translation to the interval. The
initial policy supports tail trims and whole-extent release. Interior holes
can shed physical backing without releasing their virtual reservations.
Returning interior VA is a possible later extension to the ownership API.

Candidate native operations are `TryExtend(handle, new_length)` and
`Trim(handle, new_length)`, alongside Reserve, Commit, Decommit, and Release
from the previous design. Both use the stable base and granule from that
contract. Extension reports adjacency conflicts distinctly from backing
failure. Trim rejects committed or pinned tails. Previously valid pointers
and the old extent survive recoverable failures. The native service sees
range handles and byte intervals. Guest placement, resource policy, and
sharing remain emulator responsibilities.

Guest AllocMem still returns a **contiguous guest address range**. If it
crosses two native extents, CPU translation and reads or writes crossing the
boundary must preserve guest byte order and access semantics. A native service
may need span iteration or a copy buffer, with explicit writeback and lifetime
where required. If the first experimental provider supports only allocations
within one extent, record cross-extent requests as a compatibility gap and
measure the resulting failures and fragmentation before expanding scope.
`AvailMem` and `MEMF_LARGEST` must describe what the allocator can actually
serve, with compatible Chip/Fast distinctions. Free VA and physical free
counters alone cannot establish the largest allocatable guest span.

Physical scatter backing within a contiguous virtual extent preserves
the base-plus-offset rule. The native provider can own a list of
physical runs for each append and release them after unmapping the
virtual interval. This remains distinct from solving a guest VA
collision with a second translation base. A shared environment must
own the native runs, guest heaps and published map generation so
joining or leaving a CPU context does not recreate that backing.
[R2 scatter experiment](../results/R2/2027-01-02-scatter-x86_64/PLAN.md) ·
[R3 qualification design](r3-shared-guest-qualification.md)

## Interpreter and JIT

Use the existing base-plus-offset calculation for accesses wholly inside the
committed primary range, subject to the current special-region, access width,
and wrapping rules. Dense Chip RAM retains its direct path and existing
chipset capacity and lifetime. If a primary range has holes, check committed
coverage before dereferencing its host address. A committed prefix can use a
single range comparison where its layout permits. Keep secondary extents in a
small ordered directory initially. A cached last extent for repeated sequential
accesses is a candidate optimization. Measure before adopting a dense table
whose size scales with the entire address domain.

The inspected m68kjit implementation snapshots base and size when it creates
the domain and rejects changes to either during map updates. A changed
generation also drops all translations under the existing implementation.
Variable capacity therefore needs an engine contract change even if the first
native window grows in place. Review direct data accesses, instruction fetch,
cross-boundary operations, and code validity on both backends.
[Pinned engine source](../results/A2/2027-01-01-native-elastic-primitives/raw/source-supplement.txt)

Propose a negotiated engine map revision with a stable primary base, current
direct-access limits, and an immutable view of extents and committed coverage
for each execution slice. Update that view at a quiescent boundary shared by
all CPUs of the domain. Where code generation permits, load the current
primary bounds from the domain or slice state instead of embedding changing
limits in every translated block. A common valid access can then keep the
base-plus-offset calculation. Resolve a secondary or boundary access through
a checked helper initially. For valid addresses, this adds work outside the
direct region. Measure the fast-path check and the rate of helper calls in
both interpreter and JIT workloads on each target.

Start by invalidating translations on map publication with auditable
quiescence. Measure its cost when growing frequently. Preserve cached blocks
across unrelated extent changes only after proving that they have no stale
fetch, data, address or permission assumptions, including dependencies across
pages. Distinguish map-only changes from writes or remaps of executable bytes.
Invalidate before reuse and include the host instruction-cache maintenance
required by the backend. Explicit allocation-time commitment keeps guest OOM
on the guest allocation path. An invalid guest access still follows the
emulator's defined behavior.

## Multiple execution contexts in one guest address space

The pinned code already shares a context across related guest tasks and
defines JIT CPU objects separately from its engine domain. The proposal
extends that ownership model. It does not assume today's independently
created m68kemu contexts can become peers merely by using the same RAM pointer.
Existing context creation, task references, and engine state illustrate the
boundary of the change. [Current architecture](current-architecture.md) ·
[Pinned engine ABI](../results/A2/2027-01-01-native-elastic-primitives/raw/source-contracts.txt)

| Owner | State and responsibilities |
| --- | --- |
| Guest address space | Architectural profile, guest ranges, Chip RAM and chipset state for that machine, allocator and MemHeaders, guest-visible pointers and handles, backing ownership, map publication, and shared translated-code validity. |
| Execution context | Registers, stack ownership, execution and scheduling state, and its attachment to the space. Each execution context uses its own engine CPU object when an engine is active. |
| Native I/O and retained users | Explicit references to the space and pinned spans through completion, safe teardown, and any copy writeback. |

First qualify explicit attachment for related execution contexts in the same
guest environment. Stable guest pointers can pass between those contexts
because the allocator, special regions, and handles have one meaning. Define
which allocations belong to an execution context and which survive its exit.
Unrelated applications that expect private vectors, library bases, or chipset
state keep separate guest spaces. Sharing selected buffers across separate
spaces would be a different API.

Use one engine domain and one serialization boundary per shared guest space
initially. Reuse the existing execution serialization where its contract fits.
This permits interleaved execution without assuming concurrent JIT execution
or adding a separate translation cache per execution context. A mutation
requested by a running guest crosses to the host at a safe boundary. The
mutator must not wait for a slice, callback, or I/O completion that itself waits
on the mutator's lock. Release execution state on detach, and reclaim the space
only after its last execution and retained native reference have gone. Shared
backing is charged once. Per-context stacks, registers, and other private
resources still incur their own costs.

## Alternatives and review gates

| Design | Benefit | Limiting case |
| --- | --- | --- |
| One window with in-place growth and tail trim | Simplest direct address rule and contiguous CPU view. | An adjacent reservation can block growth with plenty of RAM and other VA available. It is not sufficient as the only provider. |
| Primary window plus additional extents | Preserves the common direct path and grows past local VA conflicts. | Adds checked slow access, map publication, and span handling. Frequent misses or resizing may outweigh savings. |
| Software-segmented Fast RAM with dense Chip RAM | Uses existing accounted native allocations without requiring a new native VA owner. | Fast RAM uses software translation. Spans crossing segments may need iteration or copying, and the JIT needs corresponding changes. |

Evaluate the hybrid extent design first in the review because it addresses
the collision case while preserving the current translation rule where
possible. Keep pure segmentation as the comparison and as a possible provider
on ports without the native service. Neither full provider was measured in A2.
The previous engineering estimate covered the original service scope. It does
not size resize operations, multi-extent engine integration, or sharing.

Before approval of any experimental implementation, agree on a guest profile,
publication and invalidation semantics, the first sharing boundary, a common
workload set, and the following acceptance cases:

1. Start with only the ranges needed for startup, grow and shrink both reserved
   VA and backing, and reconcile payload, retained tables, and shared charges.
   Exercise fragmented VA and an explicit adjacent collision. Check address
   and byte stability and distinguish VA, guest-address, and physical failures.
2. Cross extent, page, and special-region boundaries in data, instruction fetch,
   and native spans. Verify width, endianness, pins, rollback, and stale-code
   prevention. Compare allocation failures and LARGEST on identical workloads.
3. Attach two execution contexts, pass guest pointers between them, grow from
   one and observe from the other, then detach while an I/O pin is held.
   Confirm visibility and one physical charge, safe teardown, and independent
   address spaces for unrelated launches.
4. Compare direct access, extent lookups, retained memory, mapping and
   synchronization costs, cache invalidations, and native buffer copies on
   equivalent interpreter and real JIT runs using the two native architectures.
   Freeze workload and timing gates before measuring. Repeat earlier A2
   primitives only when a changed contract needs a regression check.

This revision ends at architectural review. The accepted A2 evidence remains
the basis for the proposed next experiment. Kernel implementation, experimental
providers, R2, and upstream PRs require separate authorization.
