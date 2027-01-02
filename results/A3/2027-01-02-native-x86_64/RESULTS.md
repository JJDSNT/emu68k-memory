# A3 native x86_64 results

**Reservation, physical elasticity, and virtual resizing passed the bounded
native fixture. A3.4 provides functional qualification and descriptive costs,
with simultaneous mutation, large-scale fragmentation, and hardware
performance still open.** The experimental allocator uses a private
reservation registry and the existing native mapping and Exec/TLSF paths.
No guest emulator is involved in these measurements.

Six independent standalone boots completed in QEMU/TCG, with three original
kernels and three experimental kernels. The new boot package changes the PC
kernel only. Other boot modules and the same test executable are shared
between arms. The FAT startup selects baseline or candidate. Raw boot
manifests pin each input. Each candidate boot passed all 43 checks.
[Preregistration](PLAN.md) · [Derived results](analysis.json)

| Stage | Result | Evidence and scope |
| --- | --- | --- |
| A3.1 reservation | PASS | Simultaneously reserved 8 KiB, 64 MiB and 2 GiB on a VM whose native allocator reported 804,741,169 total bytes. No payload allocation and no change to the general or low free counter during reservation. Overlap and out-of-range requests failed. Public map and unmap attempts against the protected arena were rejected. |
| A3.2 physical elasticity | PASS | The first commit consumed 32,768 bytes. The next 4 KiB page used another 8,192-byte TLSF block. Both arrived clear. Decommit returned exactly 8,192 bytes and the other page retained its marker. A live reservation could not be released. |
| A3.3 virtual elasticity | PASS | Grew a window from 8 to 16 KiB at the same base. A real adjacent reservation blocked the next extension. A separate extent took writable backing. Trim refused a live tail, then shortened the original window to 4 KiB after decommit. Another reservation acquired the released 12 KiB range. Both extents kept live data at their original pointers. |
| A3.4 qualification | PARTIAL | Reconciled conventional allocations and payload recovery. Measured first-use retention and repeated reuse. Two tasks on distinct CPUs exercised overlapping reservation rejection and subsequent reuse. Simultaneous map writers, starvation, full metadata pressure, and long-running fragmentation remain unqualified. |

The first mapping retained **24 KiB** after all payloads and reservations were
released, in each of three candidate boots. This is consistent with three
8 KiB raw table allocations for a fresh PML4 slot. The probe observed the
counter change and inspected the allocator source. It did not independently
instrument or attribute each table. Another **4,488 bytes** is the size of the
fixture's static registry and control fields, already present at boot. This
figure excludes code and linker padding. The subsequent **30 cycles per boot**
in the same region added no retention and left the largest native free block
unchanged across those cycles. Reuse of one table hierarchy does not establish
bounded memory growth across distinct address regions.

The mapper used a whole 8 KiB native allocation to provide one aligned 4 KiB
interior page. This keeps the standard TLSF ownership unit and avoids making
an aligned allocator a prerequisite. The cost matters for small commitments.
The probe returned the entire original token after synchronous unmap. These
are native accounting figures and do not measure host RSS or physical
residency. No failed-mapping fault injection was performed.

## Costs and conventional allocation

All **13,824 conventional AllocMem/FreeMem pairs per arm** completed correctly
with exact per-batch free and largest-block recovery. Each boot ran 18 batches
of 256 alloc/free pairs, using 128 B, 4 KiB, 64 KiB, and 1 MiB, with nine
batches before and nine after the candidate tests or the equivalent baseline
point. The candidate's largest native free block after the whole elastic
sequence includes the effect of retained tables. The raw logs record both
free and largest counters. The fixed blocked interval also demonstrates a
virtual fragmentation failure despite available native RAM and other VA.
Neither measures fragmentation under realistic long-lived mixed allocations.

| Boot pair | Baseline median µs per alloc/free pair | Candidate median µs | Candidate change |
| --- | ---: | ---: | ---: |
| 1 | 250.39 | 244.60 | −2.32% |
| 2 | 239.54 | 253.09 | +5.66% |
| 3 | 238.95 | 249.16 | +4.27% |

The boot order was baseline/candidate, candidate/baseline, baseline/candidate.
Timings use the guest ReadEClock at 1,193,180 Hz. Each boot median comes from
the 18 batch averages. Three boot pairs under TCG with changes in both
directions are insufficient for a noninferiority or hardware latency claim.
The first commit took 3,251–5,230 ticks, subsequent single-page commit took
662–1,160 ticks, and 30 warm cycles took 14,601–17,903 ticks across the three
runs. The reservation scenario timer includes check output, so it is not
isolated reserve latency. The prototype uses global try-serialization. The
two-task check tests competing ownership and cleanup across CPUs, not
simultaneous mapper entry, retry fairness, or concurrent readers of live pages.

## Assessment for the owner

The smallest design worth carrying forward separates range ownership from
TLSF allocation and grows by adjacent extension or an independent extent.
Keeping extents independent avoids relying on adjacent VA under pressure.
Small guarded experiments established functional feasibility on this PC
configuration. The remaining cost questions are padding per backing unit,
retained table growth across widely separated extents, allocator and mapper
contention, and time spent on cold page table construction.

The experimental limits of 16 registry entries, 16 backing records per
reservation, and one platform-designated PML4 slot are fixture bounds. The
registry uses Task ownership and an explicit address in the selected slot.
There are no leases, stale-handle protection, automatic task cleanup, or
production-ready placement policy. A future implementation needs a bounded
metadata policy or qualified table reclamation, broader mapping-path audit,
and a measured strategy for aligned allocations. Keep the separate extent
as a fallback and benchmark it against contiguous growth before deciding how
much translation work to take into the consumer.

All results are specific to native PC SMP in QEMU/TCG. A4 replication,
R2 emulator integration, and R3 memory sharing remain separate decisions.
The experimental kernel, probe, and patch are research artifacts.
