# A2 extension: what native AROS actually provides

2027-01-01 UTC. Native AROS on both tested architectures can construct a stable
contiguous CPU view from separately allocated backing, unmap a page, return its
owned backing block to Exec, and repopulate the same virtual offset with a
different physical page while preserving the remaining live page. This is a
positive primitive result. A complete sparse guest provider is **not** demonstrated:
the only supported ownership used here is an already physically charged RAM
window. No usable independent virtual reservation contract was found in the
examined public Exec/kernel/PosixC/VMM interfaces.

[Comparative alternatives and required changes](DESIGN-COMPARISON.md),
[precise capability gaps](MISSING-CAPABILITIES.md), [capability matrix](CAPABILITIES.md),
[environment](ENVIRONMENT.md), [reproduction](REPRODUCE.md),
[recomputed analysis](analysis.json), [all cycle rows](cycles.csv),
[all counter snapshots](snapshots.csv), [physical replacement witness](replacement.csv).

## Experiments and results

| Observation | Native x86_64 | Native AArch64 |
| --- | --- | --- |
| Independent boots | 4 | 4 |
| Alias/unmap/free/reback cycles | 140 PASS | 140 PASS |
| Same physical page reused after release | 105 cycles | 105 cycles |
| Different physical page at same virtual offset, old page independently reused | 35 PASS | 35 PASS |
| Native backing block returned after unmap | 12288 bytes/cycle | 12288 bytes/cycle |
| Native memory returned by unmap alone | 0 bytes/cycle | 0 bytes/cycle |
| First-use mapping allocation retained after full payload teardown | 8192 bytes/boot | 8192 bytes/boot |
| Additional retained bytes in later cycles of that boot | 0 | 0 |
|64 KiB MEMF_VIRTUAL charge | 65536 bytes, same as ordinary allocation | 65536 bytes, same as ordinary allocation |
|4 GiB MEMF_VIRTUAL request, native RAM below request | 8/8 NULL,0charge/drift | 8/8 NULL,0charge/drift |
| Alias-aware generic virtual-to-physical result | 0/140; returns window instead of donor | 0/140; returns window instead of donor |
| Native JIT fixture | 23 checks/boot,92total PASS | 23 checks/boot,92total PASS |
| JIT's actual guest-memory native span | Above4GiB,65536 bytes | Below4GiB,65536 bytes |
| Observed configured VA width | 48 bits | 39 bits |

Primary boot plus two fixed independent replicas each run 5pilot/30repeat cycles.
The fourth boot changes only the physical-replacement diagnostic, frozen before
measurement in REPLACEMENT-PLAN.md: after freeing B, a witness allocation holds
its former physical page, forcing B2 elsewhere. New window writes reach B2 and
do not corrupt the witness. The original105same-page cycles remain visible;
no failed run was replaced or counted as a success. See [replica plan](REPLICATION-PLAN.md).

Each cycle owns a24KiB window block and initially two12KiB donor blocks, selecting
whole4KiB interior pages away from native allocator metadata. The donor pages
are physically nonadjacent under the native identity-map contract; their aliases
are virtually adjacent. Whole-page markers and a cross-page native byte view
pass. The fourth diagnostic adds a12KiB reuse witness: maximum 60 KiB owned blocks.
The mapped payload view itself is only8KiB. These intentionally conservative
alignment/padding costs are not a proposed production backing layout.

Shrink removes the second alias, verifies the first live page, then frees B.
The unmapped hole is never accessed. The12288byte free-counter increase belongs
to the whole backing allocation (one4KiB mapped page plus private padding), not
to unmap. Immediate allocator reuse with clear/new markers, including independent
reuse of old B while B2 is mapped, demonstrates usable native pool recovery.
The window remains charged throughout. Restore identity before freeing the
window/donors, and retain allocations on failed restoration; all restorations
succeeded. Free/low scopes overlap: PC high allocations leave low unchanged;
AArch64's selected RAM is entirely in the low subset.

The8192byte first-use retention repeats in every independent boot. Source shows
both mappers allocate8KiB to obtain an aligned4KiB table and retain used tables.
This is a measured non-recovered mapping cost, not payload accounting drift to
discard. Later cycles reuse that table and retain0additional bytes. This does
not prove metadata recovery for many distinct virtual regions/contexts.

## 4 GiB and reservation

MEMF_VIRTUAL exists in the header but does not provide reserve-without-backing
in the tested native AllocMem path: small requests are charged immediately and
large requests fail against available physical pools. NO_EXPUNGE prevents the
huge negative probe from invoking memory-pressure handlers. Native total RAM is
below 4 GiB in all boots, so no huge allocation is touched. This is a supported
negative result for this API/flag, not a universal proof that all virtual memory
is impossible. VMM AllocVMem is a source stub; PosixC's mmap function list entry
is commented; public Exec/kernel lists expose no separate range owner here.

The measured 48/39-bit VA configurations are large enough numerically for a4GiB
interval. Owning a collision-free interval in AROS's shared address space is a
different requirement from hardware reachability. No arbitrary high address,
firmware/MMIO hole or unbacked pointer was claimed as test-owned. A real4GiB
sparse window was therefore NOT RUN. Full guest32-bit addressing also includes
vectors/MMIO/handle namespaces; it cannot mean4GiB of freely usable guest RAM.

Current m68kemu has a fixed 32 MiB allocation and ULONG mem_size; the engine ABI
also has ULONG size and exclusive range endpoints.2^32 cannot be represented
as that size. Source-level range/arithmetic/interface changes are necessary even
if a native reservation service is supplied. A segmented logical map could
represent the address space using sparse metadata without a4GiB native block,
but is hypothetical here and changes the current base-plus-offset access path.

## Interpreter, JIT and native interoperability

Native JIT execution is now positively observed independently of hosted gating.
The original upstream probe, with only serial routing and native-span logging,
passes all 23 checks in every boot: arithmetic/loops, CPU state, exceptions,
host callbacks, invalidation, code-cache growth and teardown. Counters include
translated blocks/instructions (11/25 at the first snapshot),30runs,4014retired,
then a2500-block program returns2500 and executable cache grows1MiB→2 MiB.
PC's view is actually above 4 GiB. The engine's platform gate is unchanged.

This is the standalone engine interface over fully backed64KiB, not an elastic
m68kemu/JIT integration, full4GiB engine, paired interpreter/JIT performance
comparison, or P1 arena-placement closure. Native m68kemu execution under backing
changes remains NOT RUN. Existing direct interpreter helpers and engine domain
state assume one base and a bounded, addressable byte range. Holes require
defined guest access behavior and backing validation; remapped code requires
cache invalidation at a quiescent boundary. A segmented alternative needs
translation in both interpreter and JIT rather than silently rebasing pointers.

Generic KrnVirtualToPhysical returns the window address while the experiment
knows the donor through the native identity allocation contract. Its generic
implementation returns its input. The AArch64 CachePreDMA implementation calls
that function and returns it without shortening a physically discontinuous span.
This is an identified interoperability gap for nonidentity DMA views; no device
DMA was performed. CPU byte buffers across the alias boundary work; arbitrary
native APIs/typed structures/async retention are not thereby qualified. Future
providers need span validation, lifetime pinning, matching physical translation
or scatter/gather/bounce handling, and existing guest endian/shadow conventions.

## Scope, costs and stop

Native PC and AArch64 results are independent; no hosted capability is transferred.
PC has its pinned kernel/new engine, AArch64 an exact hashed experimental control
with limited source-to-binary provenance. Tests have one mapping caller; earlier
PC smpmmap separately tests two concurrent CPUs. This extension does not qualify
arbitrary concurrent AArch64 table edits, hardware timing, actual host residency,
fault-driven commitment, OOM rollback across large mappings or all native drivers.
Ticks in analysis are descriptive TCG observations, not a winner-selection benchmark.
The map_us field sums the two initial4KiB association calls; unmap_us and
reback_us each time one call. Identity prewarm/restoration and marker scans are
outside those fields. These are elapsed call observations, not compiler CPU time.

Inventory avoided an OS/toolchain rebuild. C fixtures reused both SDKs; the
previously absent PC JIT needed only its original module target (about59s wall
from first C compile through module completion, including intervening work).
Final preparations remain within the new600s bounds; four-boot limits reached.
Allocated workspace costs and VM elapsed times are retained in costs.json.
Old campaigns and original images remain immutable and are audited separately.

| Hypothesis | Updated native evidence | Limit |
| --- | --- | --- |
| H1 unused fixed capacity | No new native guest-demand measurement | Earlier hosted synthetic results remain supplementary |
| H2 stable view/dynamic backing at low cost | Native alias stability/replacement/recovery PASS | Independent unbacked range ownership absent; low cost/full provider unqualified;8 KiB retained cost measured |
| H3 native budget governs capacity | Ordinary donors charged, returned/reused PASS | No unbacked4GiB reservation or complete elastic guest allocation |
| H4 improved sharing reduces movement | Cross-page CPU byte view PASS | No measured copy reduction/general DMA or async API qualification |
| H5 placement independent of guest addresses | Native PC engine works with actual high64KiB span | Fixed32MiB m68kemu arena comparison and full guest portability still unqualified |

No alternative is selected as the best from these primitive tests. Review the
matrix before deciding whether the next work should supply a native range-owner
contract or compare a smaller fixed arena and a segmented/hybrid provider.
Stop for owner evaluation; no R2 or production/upstream implementation.
