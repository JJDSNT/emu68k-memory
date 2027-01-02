# A3.4 extension on standalone x86_64

**2 January 2027 · complete for owner review · qualification remains bounded.**
Aligned backing halved the observed per-page charge and returned all of that
charge on warm unmap. Empty page-table branches retained memory as new
regions were touched. Two CPUs made simultaneous requests under bounded
memory pressure and recovered the measured resources in their warm regions.
Conventional allocations passed on both kernels. A timing difference appeared
after the mapping workload, but it did not repeat with identical conventional
workloads on both kernels.

## Evidence and comparison

Source `d96306948f915be86de7628784408d8e57e6074c`, standalone AROS PC SMP
running on QEMU 8.2.2 TCG, two vCPUs, 768 MiB. Seventeen fresh boots completed
with zero probe failures. Nine primary boots tested three arms (three each).
Two supplemental boots tested concurrent callers under pressure. Six follow-up
boots (three matched pairs) used the original disk and probe mode on both
kernels. Padded and aligned primary runs use the same candidate kernel. The
private call chooses the backing mode. All other boot module hashes are common.
[Plan](PLAN.md) · [Commands and provenance](REPRODUCE.md) · [Derived metrics](measurements.json)

| Criterion | Original AROS | Experimental AROS |
| --- | --- | --- |
| Independent virtual ownership | A2 qualified native map/unmap and TLSF primitives. The control exposes no private reserve/resize contract. | Previously accepted A3.1–3.3 results cover independent reservation and stable resize. This extension added repeated reservation churn and virtual hole tests. |
| Live data-page cost, warm mapping | No elastic backing arm. | 8,192 bytes padded and 4,096 aligned per 4 KiB page in every candidate boot. Warm unmap returned the charged bytes. |
| Table and ownership costs | No elastic registry or sparse workload in this control. | 6,536 bytes of fixed registry state. Empty table branches retained 264 KiB after touching 16 regions. Repeated reuse of warm regions added zero measured bytes. |
| Ordinary allocation and fragmentation proxy | All pairs and mixed-lifetime requests completed. Free and largest counters recovered. | Same outcomes. The candidate started with roughly 12 KiB less free memory per boot. Native timings are discussed below. |
| Contention and rollback | No private transaction path to compare. Real oversized ordinary request rejected. | Both CPUs completed their loops with observed collision on the fixture lock. Real oversized native request rejected. Injected failures returned cleanly in a warm region and subsequent commit succeeded. |
| Kernel footprint | 454,712 bytes uncompressed. | 459,752 bytes uncompressed, +5,040 bytes including the initial A3 fixture. This file-size measurement does not measure runtime RAM. |

## Backing, metadata and fragmentation

- **Exact charge in the tested path.** The measured change is native
  `AvailMem(0)` across a warm mapping. The existing aligned TLSF callback at
  the pinned revision cannot be enabled blindly for this purpose. Its split
  path can admit a too-small prefix and its suffix accounting differs from
  the native shrink path. The experimental 4 KiB branch reuses native
  allocate, free/coalesce and shrink, under existing Exec header locking.
  It obtains a temporary contiguous request of `8192 + ROUNDUP(sizeof(bhdr_t))`
  bytes. The experiment eliminates the *resident* 4 KiB padding charge.
  This route can still refuse a page under physical fragmentation because the
  temporary block must fit. Native accounting includes TLSF's own header
  convention. The measurement does not establish zero allocator metadata.
- **Table growth and reuse.** Every candidate boot reserved, mapped,
  touched, unmapped and released one page in each of eight 1 GiB-spaced
  regions. The first eight retained 139,264 bytes. The next 256 cycles
  across those same eight retained zero additional bytes. Eight new regions
  retained another 131,072 bytes. Both backing paths had identical results.
  The existing PC mapper obtains each 4 KiB table in an 8 KiB padded block.
  Its unmap clears the leaves while keeping empty branches, so moving to
  new sparse regions can permanently grow the measured table footprint for
  the lifetime of the boot. The 264 KiB observation is consistent with one
  shared parent and 16 child pairs at 8 KiB each in this single PML4 slot.
  Reusing fixed ownership entries released them for further operations.
  Those entries remain static BSS, so this exercise gives no evidence of
  dynamic software metadata allocation or reclamation.
- **Physical fragmentation proxy.** Twenty waves exercised 440 requests per
  boot, with 60 simultaneous conventional allocations, sizes from 4 KiB
  to about 3 MiB, and three alternating lifetime cohorts. Every boot
  reached 440/440 with intact sentinels. The minimum live ratio of largest
  block to total free bytes was about 63.84% in every arm. Both counters
  returned to their starting values after all entries were freed. The ratio
  includes multiple native pools and is a comparative proxy. It does not
  attribute fragmentation to individual heaps, measure near-exhaustion
  behavior, or model full guest application traces.
- **Virtual fragmentation.** Twelve one-page reservations alternated six
  live pages with six holes. All attempts to place an 8 KiB range over an
  isolated hole hit a collision despite 24 KiB total free inside the band.
  The same request succeeded in a separate extent. The whole band could be
  reserved again after release. This demonstrates fragmentation and reuse
  in the controlled band. Automatic placement, long-lived mixed virtual
  layouts and real application demand distributions remain unmeasured.

## Concurrency, pressure and partial failure

CPU-pinned Tasks on CPUs 0 and 1 each completed 128
reserve/commit/decommit/release cycles and paired these with native 64 KiB
allocations. The simultaneous callers used separate warm regions. The
fixture serializes accepted mutations with one global try-lock. Total BUSY
returns in ordinary candidate boots were 41,795–51,520 padded and
25,233–27,649 aligned. The two supplemental boots overlapped the workload
with 192 MiB of held conventional allocations. They recorded 74,788 padded
and 53,341 aligned BUSY returns, no worker failure, and unchanged native free
memory across the worker phase. Counts depend on retry scheduling and are
evidence of contention rather than a throughput or fairness ranking.

In every arm, 48 held blocks consumed 192 MiB. A native
`AllocMem(AvailMem(0) + 4096, MEMF_NO_EXPUNGE)` request failed. On the
experimental arms an injected pre-allocation failure left counters
unchanged. An injected failure after a successful leaf map removed the
mapping and returned backing. A subsequent commit at the same VA debited
the expected number of bytes, read as zero, and unmapped and released
cleanly. Native free and largest counters recovered after the pressure was
removed. Counter recovery and retry are the witnesses. There was no
intentional faulting access after unmap. The test did not exhaust native
RAM or inject an actual allocator failure during a multi-page mapper
mutation. Cold page-table rollback, contending transactions on the same
region, stale aliases on other CPUs, and fairness remain open.

## Ordinary allocation timings

Each boot ran 19 batches of 256 `AllocMem`/`FreeMem` pairs with `MEMF_CLEAR`,
read and write checks, and size classes 128 B, 4 KiB, 64 KiB and 1 MiB.
ReadEClock measures the whole batch, including clearing and checks. The
table lists the median of the three boot-level medians for pre and post
phases and the median of the three individual pressure batches. Units are
milliseconds per batch. Supplementary concurrency boots are excluded.

| Arm | Early | Under 192 MiB pressure | Late |
| --- | ---: | ---: | ---: |
| Original, primary | 60.18 | 56.49 | 59.36 |
| Experimental padded, primary | 59.08 | 63.89 | 61.09 |
| Experimental aligned, primary | 60.10 | 64.01 | 61.09 |
| Original, matched conventional-only | 60.85 | 64.08 | 61.09 |
| Experimental, matched conventional-only | 59.74 | 60.15 | 60.03 |

Under pressure the primary candidate medians were about 13% higher after
the candidate had exercised private mappings. In the matched rerun
neither kernel exercised private mappings and the candidate median was
about 6% lower. The original pressure median independently shifted from
56.49 to 64.08 ms across rounds. These observations do not isolate memory
layout and prior mapping activity from TCG and host timing variability.
Boot ranges and individual timing summaries are in the measurements.
The tests found no functional regression in conventional allocation.
They do not establish performance noninferiority or a persistent
ordinary-path regression.

## Infrastructure scope and remaining work

| Layer | Reuse and demonstrated change | Production requirement still open |
| --- | --- | --- |
| Exec and TLSF | Existing native pools, counters, per-header synchronization and aligned callback. A narrow 4 KiB route used the existing `MEMF_HWALIGNED` flag, refused MungWall, and left ordinary requests on their existing paths. | Define an internal alignment contract and audit all eligible managed headers, debug modes, accounting and free/coalescing invariants. Reduce transient fit requirements if fragmentation tests warrant it. |
| PC MMU | Existing native global mapper/unmapper and SMP synchronization. Prior fixture reserves ownership in one guarded PML4 slot. | Audit cold failure and safe empty-table recycling or justify an explicit bound. Reuse aligned backing for the tables only after qualifying locking, reclamation and affected callers. |
| Reservation and lifetime | A private test vector, linear scan of 16 regions, 16 page records per region, task ownership, and one serialization lock. The layout occupies 6,536 bytes including lock and ready state (original A3 fixture: 4,488 bytes). | Lifecycle integrated with task exit or address-space ownership, sparse metadata, and rollback with clear ownership guarantees. Add a more scalable lock or index only in response to measured need. |
| Guest-facing semantics | Kept in the research contract for future evaluation. | R2 must derive guest availability and allocatability from actual native and guest constraints. R2.1 and R2.2 require separate evaluation. |

Versus the prior A3 fixture the extension added 71 and removed 11 source
lines across four files (mapper +13/−5, Exec entry +3/−0, Exec dispatch
+9/−6, TLSF +46/−0), excluding probes and scripts.
The full research patch versus original AROS is +241/−17 across eight files.
The private pieces are deliberately bounded. A production line count is
undetermined. The linked footprint, added source and registry sizes are
auditable in the [patch](kernel.patch) and [layout capture](raw/layout.txt).

The case for owner review is narrow. Aligned backing preserves TLSF with a
smaller live backing charge. Rollback and serialized concurrent callers
worked within the fixture. Table recovery across new sparse branches is a
negative result. Its magnitude and the aligned path's transient fit
requirement matter for a 1 GiB target. The conventional timing signal is
unresolved when elastic activity is present. These findings support a
decision about the next qualification step. They do not qualify production
use. The campaign stops at A3.4.
