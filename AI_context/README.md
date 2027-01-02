# Research handoff

2027-01-02 A3.5 completed nine standalone PC boots using original AROS,
frozen A3.4 and the recovery candidate. A3.5 returned all empty table
storage in the guarded slot, halved the table allocation charge and used
4 KiB aligned fits without staging. Two CPU-pinned callers and live
neighbor checks passed under the scoped workloads. The observed timings
are descriptive. The owned workspace retains the private
`codex/a35-native` overlay and COW evidence. Owner review determines A4.
[A3.5 evidence](../results/A3/2027-01-02-native-x86_64-recovery/RESULTS.md)

2027-01-02 A3.4 extension is complete for owner review. The 17 standalone PC
boots include nine primary boots, two under overlapping pressure and
concurrency, and six matched conventional-only boots. Aligned TLSF payload
charge fell from 8 KiB to 4 KiB per page. The table policy retained 264 KiB
across 16 sparse regions. No conventional allocation failed unexpectedly. A
pressure timing signal after elastic activity remains unresolved. The owned
workspace retains the private `codex/a34-native` source and boot artifacts.
A4, R2, R3 and upstream work await the owner.
[A3.4 report](../results/A3/2027-01-02-native-x86_64-robustness/RESULTS.md)

2027-01-02 A3 native PC SMP is ready for owner review. Three baseline and three
private candidate boots completed. Reservation without payload, accounted TLSF
commit/decommit, stable extension and trim, and separate extent fallback passed.
The first fresh hierarchy retained 24 KiB per candidate boot. Concurrency and
timings are bounded observations. The local owned source branch
`codex/a3-native` and candidate build contain the private experimental patch.
Reuse its immutable A2 boot inputs for the baseline. A4, R2 and R3 remain
subject to a new decision. [A3 report](../results/A3/2027-01-02-native-x86_64/RESULTS.md)

The current architectural review covers dynamic VA capacity and physical
backing, growth beyond adjacent address collisions, and explicit sharing
among related guest execution contexts. The revised design supersedes the
fixed-capacity and single-window choices. The A2 evidence remains the baseline
and the next step is owner review. [Revised design](../docs/dynamic-guest-address-space.md)

2027-01-02. The owner accepted the experimental extension of A2 and requested
an architectural proposal. The proposal covers a generic native reservation
service over Exec/TLSF and the existing MMUs, its Chip/Fast composition, and
the comparison with software segmentation. This stage is for design review.
Kernel changes, R2 and upstream PRs require separate authorization.
[Proposal](../docs/native-virtual-memory-proposal.md)

2027-01-01 A2 resumed by owner for native elasticity prerequisites; latest
[report](../results/A2/2027-01-01-native-elastic-primitives/RESULTS.md) and
[alternative matrix](../results/A2/2027-01-01-native-elastic-primitives/DESIGN-COMPARISON.md).
Existing native environments inventoried first; no OS/toolchain build. Only
original C probes and missing PC m68kjit module compiled within a new explicit
600s phase; old clocks/evidence untouched. Four native boots/target completed,
140alias/unmap/free/reback cycles each, including35forced distinct-physical-page
replacements with an old-page reuse witness.12KiB backing blocks returned to
Exec/reused; first8KiB page-table cost retained,0additional cycle drift.
MEMF_VIRTUAL is not unbacked reservation; generic vtop returns alias VA rather
than donor. Native JIT23checks x4boots pass each target (PC actual high span).
Configured VA widths48/39bits; no actual4GiB sparse window or full m68kemu
elastic integration. Key gaps: global VA ownership, alias-aware native/DMA
translation, capacity/endpoint and provider/lifetime integration. Alternatives
include smaller initial arenas and segmented/hybrid views; no winner selected.
Four-boot and compile budgets are consumed/expired; no more experiments in this
bounded phase. Results/matrix/checksums are published at248a863; the verified
publication receipt is57df287. Both native workspaces are registered closed,
no VM remains. Next step is owner evaluation, with R2 still unauthorized. The earlier handoffs below remain historical scope.

2027-01-01 native A2: actual standalone x86_64 and AArch64 probes executed;
see [results index](../results/README.md). PC kernel/BSP/base/FS/shell are pinned
d96306948f; mixed experimental FAT libraries explicitly limited. PC ordinary
210allocation/35lifetime checks pass,105ANY spans above4GiB, and unchanged
smpmmap passes on2CPUs (12800worker maps,0errors). The older native AArch64
experimental control independently passes210allocation/35lifetime checks on
one4CPU-visible QEMU boot; reported8ccf1f6826 provenance is unqualified, not a
d963 runtime. Both page-size-only queries unavailable; mapping/ownership/backing
are separate contracts. Existing images had been missed in the initial central
pair inventory; owned snapshots/COWs now reused, originals unchanged.

Native PC build budget is expired; no further compilation/reset of its clock.
Owned native workspaces `.work/a2-native-x86_64-codex` and
`.work/a2-native-aarch64-codex` retain useful artifacts within10GiB each, locally
registered. No production/upstream change or central promotion. All native
findings are partial qualification; independent common-window ownership,
incremental backing/reclaim, native emulator/JIT and workload demand remain
unqualified. Stop before R2 and present published evidence for owner review.

The following A1 handoff is retained as earlier campaign scope:

Campaign A1 has reached its bounded stop point. See
[results and independent-review summary](../results/A1/2026-12-31-linux-x86_64-d96306948f/RESULTS.md)
and [evidence index](../results/README.md).

Observed fixed native cost and selected interpreter contracts at actual high
native placements; clipboard failed in both arms. Definitive performance,
JIT/chipset, AArch64 and native reserve/map qualification remain unproved.
The research patch changes one arena flag only. No elastic-memory implementation.

Owned disposable source/build/upper layers are under `$RESEARCH/.work/a1-codex`,
registered to Codex locally; retained for review/reproduction within the 10 GiB
budget. Qualified SDK/image and other agents' trees are read-only. Review
PUBLICATION.md and remote history for verified publication status. The next
step is owner/independent review, not R2 implementation or upstream changes.
