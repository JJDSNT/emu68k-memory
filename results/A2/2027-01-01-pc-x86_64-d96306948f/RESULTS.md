# A2 native x86_64 findings

2027-01-01 UTC. AROS standalone SMP in QEMU8.2.2 TCG; two virtual CPUs,
768MiB RAM split by firmware into low and above4GiB regions. Native kernel,
BSP, legacy, base, FS and shell built from unmodified
d96306948f915be86de7628784408d8e57e6074c; compiler GCC10.5/binutils2.32.
The owned FAT volume reuses an existing experimental image with mixed library
provenance: [inventory correction](EXISTING-IMAGES.md). This qualifies the
specified kernel/probes in that fixture, not a central reference pair or hardware.

## Observed native behavior

[Raw serial](raw/native-existing-volume-serial.txt),
[boot manifest](raw/native-existing-volume-manifest.json),
[lifecycle](raw/native-existing-volume-lifecycle.json),
[independent analysis](analysis.json), [allocation rows](allocations.csv).

Five pilot cycles and30repeat cycles for each of six size/flag combinations:
210 ordinary allocations plus35 independent two-block lifetime checks all pass.
Sizes4096/65536/1048576, flags ANY and31BIT. Actual requested bytes equal the
observed charge in all210 cases. General and low counters return exactly to
their pre-allocation values; measured drift0bytes for these payload cycles.
Clear initialization, stride/last-byte markers, stable live views and remaining
block contents all pass. These are within one successful native boot, not
35independent boots or proof of global SMP allocator quiescence.

All105 ANY spans are actually above4GiB; all105 constrained spans end below2GiB.
ANY allocations leave the low-pool counter unchanged;31BIT allocations charge
that overlapping subset as well as general free memory. General free at the
probe's warmed snapshots is792181632bytes; low free261851824bytes. These are
allocator counters, not host RSS or summed independent physical budgets.
Native headers report managed memory and include the high region up to
0x120000000. Runtime observations and pinned startup source select native TLSF.

`KrnStatMemoryA` page-size-only returns unavailable in both observer lifetimes,
leaving its sentinel untouched. Page budget, committed/resident bytes and actual
page-size query result remainNA. No `KrnAllocPages` or generic page-budget walk
was attempted. This does **not** imply absence of the native hardware MMU.

The unchanged upstream `developer/debug/test/smp/smpmmap.c` executes on2CPUs:
phase1 passes20000reader sweeps while splitting a2MiB mapping and preserving
neighbouring live bytes. Both concurrent scenarios pass: shared and separate
2MiB regions, each worker3200map cycles per scenario,12800total,0errors.
Final upstream verdict:2PASS,0FAIL,0INVALID. Test-owned initially identity-mapped
AllocMem memory is restored before source-defined cleanup. This is finite
mapping/SMP behavior, not separate range ownership or fresh backing. The original
test records no before/after native budget counters; retained page-table charge
and complete mapping-test accounting recovery remainNA.

ReadEClock calibrations each use20000reads, frequency1193180Hz, no backward
steps, minimum positive increment1tick. Raw operation ticks include clearing
and the effects of emulation. No native performance noninferiority or hardware
latency claim is made; hosted timing thresholds are not imported.

## Gates, failures and limitations

Common-window reserve/back/reclaim/reestablish is NOT RUN: a supported separate
virtual range ownership contract was not established. Hardware map/unmap works
in the tested owned identity region; it is not enough to choose arbitrary unused
addresses or return backing while aliases/native references remain live.
See [capability matrix](CAPABILITIES.md) and [design comparison](DESIGN-COMPARISON.md).

The first native ISO attempt timed out300s with no serial/probe marker; retain
[its lifecycle](raw/native-capability-pilot-lifecycle.json) and raw038. The second
uses the existing FAT-volume recipe, IDE, i440fx and correct native debug option.
Changes were frozen before measurement in commit1cdccfd. The boot fixture was
repaired; no source memory-manager change or hosted fallback was made.
The VM remained running after complete markers and was terminated at300s;
guest poweroff is unqualified. The original failed-pilot branch relies on that
poweroff and should explicitly Quit in a future fixture. Both measured observer
stages actually passed, so this weakness did not invalidate the mapping gate.

Aggregate build failures include missing catalogs/cache inputs, a read-only
toolchain-prefix write attempt, MetaMake generation/path issues and optional
Trident GUI prerequisites. Original logs survive. Building only native memory
boot dependencies yielded usable native kernel/C probes within the one-hour
wall budget. `libatomic` runtime was built locally using the existing compiler;
the compiler, assembler and linker were not rebuilt. C++ linking still fails
on unresolved runtime symbols (raw037); complete default image and integrated
C/C++ SDK qualification are therefore BLOCKED. No more compilation follows the
expired budget. Native JIT, fixed-arena placement comparison, chipset, native
clipboard and representative native guest workloads remain BLOCKED/NOT RUN;
hosted results do not fill those cells. No production or upstream patch.
Measured first-build to final attempted compile wall interval3568.98s; allocated
workspace storage about5.54GB at the recorded snapshot. See [costs](costs.json).

## Hypotheses and review boundary

| Hypothesis | Native disposition | Evidence/limit |
| --- | --- | --- |
| H1 unused fixed capacity | NOT RUN natively | Hosted synthetic demand remains supplementary; no native guest workload HWM |
| H2 stable view with dynamic backing at low cost | NOT RUN | Owned map/SMP behavior passes; independent ownership and incremental backing unestablished |
| H3 native budget governs capacity | Ordinary payload accounting PASS; elastic capacity NOT RUN | 210charged/recovered native allocations,35lifetime checks; no sparse capacity provider |
| H4 improved sharing reduces movement | NOT RUN | No new sharing implementation/copy reduction measurement |
| H5 independent native placement | Ordinary native allocations above4GiB PASS; guest arena/JIT BLOCKED | 105high spans; no native emulator/JIT arena comparison |

Recommend a bounded follow-up only after owner review: identify a supported
virtual range owner, backed-page accounting compatible with TLSF and a complete
mapping/reclamation synchronization contract. The falsifier is failure to keep
stable owned offsets while charging/releasing payload without collisions or
live-reference violations. If those prerequisites cannot be met, compare a
smaller fixed arena and explicitly costed segmented native spans in a separately
authorized campaign. A passing mapping test does not authorize R2 or a kernel
reservation subsystem. Preserve A1 and hosted A2; publish and stop for review.
