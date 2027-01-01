# A2 independent-review handoff

2027-01-01 UTC. Partial qualification published at the research stop point;
no R2, production elastic provider, central SDK promotion or upstream change.
See [index](../README.md) for every plan, raw artifact and reproduction command.

The native-reference amendment is applied: actual standalone targets are the
architectural reference. Frozen Unix-hosted A2 remains supplementary; its
memory capabilities/limitations are not transferred to standalone AROS.

| Work item | Result | Material limit |
| --- | --- | --- |
| A2.1 native x86_64 | 210ordinary allocation and35independent lifetime checks PASS;105ANY spans above4GiB; unchanged smpmmap PASS,12800worker maps/0errors | One successful QEMU TCG boot, exact d96306948f native kernel; experimental FAT library provenance, no mapping budget snapshots |
| A2.1 native AArch64 | Independently210ordinary allocation and35lifetime checks PASS | One QEMU raspi3b1GiB boot,4CPUs visible; older experimental control reported8ccf1f6826, exact source correspondence unqualified; mapping NOT RUN |
| A2.1 reserve/back/reclaim | NOT RUN on both native targets | Supported separate virtual range ownership and compatible accounted backing/reclamation contracts unestablished; unavailable generic page query is not absence of hardware MMU |
| A2.2 placement/timing | Hosted30paired boots/arm,540contexts;13gates PASS,2INCONCLUSIVE | Minimal Execute estimate+15.98%,CI+8.92%–22.99%,10%gate unqualified; native interpreter/JIT high-arena qualification BLOCKED |
| A2.3 integration/demand | Hosted native-service clipboard5/5perarm PASS; guest read fails both arms after cleanup correction; four original synthetic demand classes PASS | These native-service calls run within hosted AROS; not standalone clipboard qualification. Demand HWM4KiB–8MiB is synthetic, not representative applications |
| A2.4 comparison | Fixed arena, smaller arena, sparse contiguous view, segmented/hybrid assessed | Sparse view remains a hypothesis, costs and ownership not established; no zero-copy/savings/performance claim |

Existing native images were available in `aros-crt/.work` but missed by the
initial inventory focused on qualified central pairs. The correction and owned
snapshot/COW reuse are documented; originals remain unchanged. The initial PC
build spent3568.98s from first build to final attempted compile, about5.54GB
allocated workspace at the recorded snapshot; C++ linkage remains blocked.
Reusing AArch64's existing control needed about10.64s preparation instead of an
OS/toolchain rebuild. These are observed costs of different preparations, not
a controlled performance comparison.

Native probes establish payload charge/recovery, byte initialization and live
allocation stability. Native PC also establishes finite owned identity-remap
and concurrent mapping behavior. They establish neither an independent virtual
reservation nor new incremental backing, host residency or complete page-table
recovery. Both native page-size-only queries are unavailable; page budgets stayNA.
All native VMs reached their300s bound, including those with complete successful
probe markers. Guest poweroff is unqualified; transport timeout does not erase
completed measurements or convert incomplete attempts into passes.

| Hypothesis | A2 evidence | Review disposition |
| --- | --- | --- |
| H1 unused fixed capacity | Hosted32MiB arena with synthetic payload HWM4KiB–8MiB | Supported only for these workloads; native representative demand unqualified |
| H2 stable view with dynamic backing at low cost | Native PC mapping/SMP behavior PASS; ownership/backing progression NOT RUN | Unqualified for elasticity and cost |
| H3 native budget governs scalable capacity | Ordinary native charge/recovery PASS independently on both targets | Sparse/scalable capacity NOT RUN; overlapping free counters are not residency |
| H4 improved sharing reduces movement | Existing byte-buffer/lifetime paths documented; no new sharing | Improvement/copy reduction NOT RUN |
| H5 independent native placement | Hosted selected interpreter contracts at actual high arenas; native PC ordinary high spans | Native guest/JIT placement BLOCKED; P1 overall remains INCONCLUSIVE |

Next bounded decision for the owner: establish a supported virtual range owner,
TLSF-compatible accounted backing and synchronization/reclamation contracts on
a source/SDK/runtime-qualified native control. Then design an independently
reviewable experiment that can fail by collision, moved live offsets, budget
drift or unreclaimed mapping costs. If the ownership gate cannot be satisfied,
measure smaller fixed arenas and the real cross-segment native/JIT costs of a
hybrid alternative under a new authorization. Do not implement a missing kernel
subsystem or begin R2 as part of A2. Preserve Chip RAM, guest reserved ranges,
pointer/buffer lifetime and the distinction between guest32-bit space and usable RAM.

[Preservation audit](2027-01-01-pc-x86_64-d96306948f/raw/final-preservation-audit.json)
verifies all128A1 and489frozen hosted A2 checksummed files, original A1 tree
identity, unchanged hosted history since its receipt checkpoint and unchanged
native source images. Native reports contain raw data, analyzers, verdicts,
source/provenance limits and checksums; PUBLICATION receipts identify verified
remote commits separately to avoid self-referential artifact hashes.
