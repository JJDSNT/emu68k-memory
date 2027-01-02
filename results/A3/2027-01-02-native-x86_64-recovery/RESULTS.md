# A3.5 recovery and efficiency on standalone x86_64

**2 January 2027 · complete for owner review.** In the guarded PC slot,
A3.5 recovered every table allocated by the sparse test and halved the
charge per table from 8 KiB to 4 KiB. Direct placement in the existing
TLSF free lists used aligned 4 KiB holes that the A3.4 staging path could
not use. Nine fresh standalone boots on QEMU TCG completed without probe
failures. Evidence supports an A4 replication decision for the bounded
design. General kernel reclamation and AArch64 runtime behavior remain
open.

[Plan](PLAN.md) · [Source audit](SOURCE-AUDIT.md) · [Reproduction](REPRODUCE.md) · [Measurements](measurements.json) · [Raw evidence](raw/)

## Original and experimental configurations

All arms used AROS `d96306948f915be86de7628784408d8e57e6074c`, the same
standalone PC SMP fixture with 768 MiB and two vCPUs, the same probe binary,
and identical boot modules other than the selected kernel. The original arm
ran the conventional workload. A3.4 used the frozen experimental kernel and
its aligned payload path. A3.5 replaced the aligned callback's private
single-page branch and added retirement for the guarded slot.

| Measure | Original | Frozen A3.4 | A3.5 |
| --- | ---: | ---: | ---: |
| Conventional allocation/free pairs per boot, all successful | 4,864 | 4,864 | 4,864 |
| Mixed conventional requests per boot, all successful | 440 | 440 | 440 |
| Cold live charge for one mapped 4 KiB page and three private tables | Outside original fixture contract | 28 KiB | 16 KiB |
| Physical charge per 4 KiB private table | Outside original fixture contract | 8 KiB | 4 KiB |
| Retained after cycling across 16 sparse regions | Outside original fixture contract | 264 KiB | 0 |
| End-to-end free-byte deficit after the full probe | 0 | 288 KiB | 0 |
| Static private registry (bytes) | 0 | 6,536 | 6,536 |
| Uncompressed kernel object (bytes) | 454,712 | 459,752 | 464,800 |

The native accounting delta for the cold live mapping is 28,672 versus
16,384 bytes. The three tables and one aligned data page account for the
observed totals. The registry remains fixed BSS with 16 reservation slots
and 16 backing records per reservation. It has no measured per-table
heap growth. The pool adds two fields and retirement uses a three-pointer
stack array. The aligned address serves as the donor for all tables in
this slot. The kernel object's larger file size does not measure resident
RAM. Observed initial free memory was about 4 KiB lower on A3.5 than A3.4
before the private workload.

## Recovery, live mappings and failure

- **Sparse growth.** Each candidate boot committed, touched, unmapped and
  released one page in eight regions spaced at 1 GiB intervals, repeated
  256 cycles in those regions, and cycled through eight new ones. A3.4
  retained 136 KiB, 0 additional bytes and another 128 KiB across those
  waves. A3.5 ended each wave at its starting free-byte count. The
  additional same/different hierarchy branch test left 24 KiB more
  retained on A3.4 and zero on A3.5.
- **Active mappings.** A parent task kept a live alias while other aliases
  were committed and removed in the same leaf table, in another leaf
  table under the same directory, and in another directory under the
  same upper-level table. The witness remained readable and intact.
  Two CPU-pinned workers subsequently observed a shared live sentinel
  while each completed 128 independent private cycles and 128
  conventional alloc/free pairs. The workload overlapped 192 MiB of held
  allocations in both candidate arms. BUSY returns confirmed real
  overlap. Accepted mutations remained serialized. The additional A3.5
  retries are scheduling observations, with no fairness or throughput
  conclusion.
- **Rollback.** Under that pressure A3.5 forced a partially filled table
  pool, a map that stopped after installing the first parent, and a
  map that stopped after the leaf had been installed. All three returned
  the expected error, with zero residual native free-byte deficit. The
  reservation could then be released and reused successfully. The ordinary
  oversized native request also failed as expected in each arm.
- **Limits.** The probe did not deliberately access removed mappings or
  force reassignment of a retired page at the same physical address while
  another CPU held an old translation. It verified concurrent live
  aliases and normal synchronous shootdowns in this topology. No
  arbitrary multi-page rollback, unrelated table reclamation, interrupt
  context reclamation, bare-metal stress or CPU hotplug was exercised.
  The ownership and SMP proof obligation for those cases is different.
  [Source audit](SOURCE-AUDIT.md)

## Fragmentation and costs of direct placement

The direct TLSF branch searches the existing size-class lists for a free
block with a legal aligned payload, removes that block and returns
representable prefix/suffix pieces to the same lists. It uses no temporary
large busy block and preserves ordinary native allocation paths. A tail
too small to hold a free header and links is absorbed into the allocated
block. A prefix too small to be representable advances the candidate to
the next alignment. The path therefore still needs a physically contiguous
aligned page with representable boundaries. The size-class search can
traverse multiple free blocks under the allocator lock, with cost
dependent on fragmentation. No worst-case time bound was qualified.

The isolated test used three holes of 4,608 bytes in the same TLSF size
class, with two legal aligned placements. The old A3.4 branch and the
new branch ran inside the same native fixture and heap layout. The
A3.4 staging request was larger than every hole and failed. Direct
placement obtained two pages, refused a third, and recovered the heap
counters after release. Across 128 cycles per boot it made 256 successful
placements and cleared previously written markers. The original kernel
had no corresponding private alignment entry. This is a deliberately
fragmented TLSF witness, with real allocator refusal and successful
recovery. It is neither a whole-system exhaustion test nor evidence of
the worst-case free-list traversal cost. The ordinary mixed-lifetime
proxy delivered 440/440 requests and restored free and largest counters
in every boot across all arms.

## Timings and code size

ReadEClock measures full 256-pair ordinary batches, including clearing
and sentinel checks. Values are median milliseconds, with min–max across
the three boot values in parentheses. Early and late phases use the median
of nine batches per boot. The pressure phase is one batch per boot.

| Arm | Early | Under 192 MiB pressure | Late |
| --- | ---: | ---: | ---: |
| Original | 60.57 (60.21–61.49) | 63.01 (58.32–64.38) | 61.94 (61.93–64.50) |
| A3.4 | 59.70 (59.50–61.58) | 66.22 (63.95–69.78) | 62.71 (62.41–65.99) |
| A3.5 | 61.54 (59.36–61.63) | 64.62 (64.23–66.43) | 62.26 (62.14–62.85) |

The 256 repeated-region cycles took a median of 128.28 ms in A3.4 and
146.04 ms in A3.5. A3.4 reused warm tables, while A3.5 repeatedly allocated
and reclaimed three levels. These timings quantify the observed workload
with that policy and probe on QEMU. Host variation, allocator history and
the different amount of work prevent treating the timing differences as
proven regressions or gains. Ordinary allocations had no functional
regression in these runs.

The research delta from A3.4 is **209 additions and 19 removals** across
the PC mapper (+82/−16), unmapper (+9/−2) and TLSF (+118/−1). It includes
fault controls, the embedded fragmentation probe and the retained A3.4
path used as its control. No second allocator was introduced. The
cumulative patch from original AROS is +441/−27 across eight files.
[A3.5 patch](kernel.patch) · [Layout capture](raw/layout.txt)

## Decision at the stop point

The core hypothesis passed in the scoped x86_64 arm. A demand-driven
mapping can return both its data page and its empty table storage. For
an A4 replication, the reusable parts are the aligned TLSF operation,
provenance contract and accounting probes. The port-specific work is
synchronizing walkers, detaching descriptors and completing the proper
invalidation before reuse. Production-wide reclamation would additionally
need explicit provenance for mixed boot and runtime tables, a safe
preflight and a policy for callers that can only request asynchronous
invalidation. Direct-placement search cost and the allocate/free churn
from immediate reclamation remain tradeoffs to measure on the constrained
target. A3.5 ends at owner review.
