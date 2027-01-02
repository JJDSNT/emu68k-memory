# Research roadmap

The goal is for Amiga 68k applications to use AROS memory as naturally and
efficiently as native applications. Grow virtual capacity and physical backing
on demand and return unused resources. Preserve live addresses and
base-plus-offset where practical. Reuse Exec, TLSF and the MMU, protect
conventional AROS workloads, and keep low-memory targets in scope. Separate
execution state from address-space ownership. Guest architecture and
available resources determine capacity, with neither a mandatory 32 MiB
arena nor a mandatory 4 GiB reservation per context.

| Stage | Scope | Status |
| --- | --- | --- |
| A1 and A2 | Baselines and native mapping, accounting, placement, and JIT primitive evidence. | Completed. The owner accepted the A2 extension. |
| A3.1 | Reserve different virtual capacities independently of payload and check competing mappings. | Functional result accepted. |
| A3.2 | Incrementally map and unmap accounted TLSF backing and verify its return. | Functional result accepted. |
| A3.3 | Extend and trim without moving live addresses and test a separate extent when adjacency is blocked. | Functional result accepted. |
| A3.4 | Qualify aligned backing, metadata growth, contention, partial failure, fragmentation under mixed lifetimes, and conventional allocation behavior. | Owner accepted the bounded results. |
| A3.5 | Recover empty page tables, reduce their backing cost, and qualify TLSF aligned placement under fragmentation in native x86_64. | Owner accepted the bounded results and closed A3. |
| R2.1 | Integrate the interpreter. Preserve chipset-specific Chip RAM and grow or shrink Fast RAM under the guest and native resource contracts. | The x86_64 prototype demonstrated same-base growth with physically separate TLSF runs under native fragmentation. Prospective availability and chipset-specific behavior remain open. |
| R2.2 | Qualify dynamic maps, direct translation, additional segments, translated-code validity, invalidation, and synchronization in the JIT. Demonstrate real 68k applications in both interpreter and JIT and compare with the original. | The JIT translated the scatter-backed workload at a stable base. GNU makeinfo and GNU Make passed their selected RAM-backed workloads in both modes. Extreme fragmentation exposed engine-startup limits. Secondary guest extents and broader invalidation remain open. |
| A4 | Replicate on native AArch64, including Raspberry Pi 3B with 1 GiB. Measure physical and metadata costs, fragmentation, performance, and MMU differences. Reuse generic mechanisms across ports. | Separate approval required. |
| R3 | Qualify explicit shared Amiga environments, shared OS structures and pointers, independent exit and resource lifetime, physical sharing, and continued support for independent environments. | Qualification plan prepared. Runtime work remains pending. |

In R2, guest `AvailMem()`, `AllocMem()`, `AllocVec()`, `FreeMem()`, and `FreeVec()` must reflect what
AROS can actually supply under guest requirements. Report compatible usable
memory and largest allocatable extent with native free memory, fragmentation,
guest address availability, and infrastructure costs taken into account.
Include eligible capacity that can be backed on allocation. Shared availability
is advisory. Allocation succeeds only after backing is secured, and free
returns eligible backing once remaining users and granularity permit it.

Each stage compares functionality, consumption, performance, compatibility,
robustness, and implementation complexity against the original. Record concrete
scenarios the original cannot serve and the candidate can. The cumulative
comparison is the intended central argument of the project README.

[A3 results](../results/A3/2027-01-02-native-x86_64/RESULTS.md) ·
[A3.4 extension](../results/A3/2027-01-02-native-x86_64-robustness/RESULTS.md) ·
[A3.5 recovery and efficiency](../results/A3/2027-01-02-native-x86_64-recovery/RESULTS.md) ·
[R2 native x86_64 integration](../results/R2/2027-01-02-native-x86_64/RESULTS.md) ·
[R2 scatter backing](../results/R2/2027-01-02-scatter-x86_64/RESULTS.md) ·
[R3 shared guest qualification](r3-shared-guest-qualification.md) ·
[A3 plan and acceptance gates](../results/A3/2027-01-02-native-x86_64/PLAN.md) ·
[Dynamic guest memory design](dynamic-guest-address-space.md) ·
[Evidence index](../results/README.md)
