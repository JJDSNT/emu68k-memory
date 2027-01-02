# Research roadmap

The owner approved the architectural direction and authorized A3 on native
x86_64. Grow virtual capacity and physical backing on demand. Preserve stable
addresses, keep base-plus-offset where practical, and reuse Exec, TLSF, and
the native MMU. Treat execution state and guest memory as separate ownership
domains. A 32-bit guest address domain does not require a fixed 4 GiB native
reservation or guarantee 4 GiB of usable guest RAM.

| Stage | Scope | Status |
| --- | --- | --- |
| A1 and A2 | Baselines and native mapping, accounting, placement, and JIT primitive evidence. | Preserved. The owner accepted the A2 extension. |
| A3.1 | Reserve different virtual capacities independently of payload and check competing mappings. | Passed in the native x86_64 fixture. |
| A3.2 | Incrementally map and unmap accounted TLSF backing and verify its return. | Passed in the native x86_64 fixture. |
| A3.3 | Extend and trim without moving live addresses and test a separate extent when adjacency is blocked. | Passed in the native x86_64 fixture. |
| A3.4 | Measure overhead, fragmentation, contention, recovery, and conventional allocation behavior. | Bounded functional checks and descriptive costs complete. Broader qualification partial. |
| A4 | Replicate on native AArch64, including the Raspberry Pi 3B 1 GiB profile. | Separate approval required. |
| R2 | Integrate the qualified design with m68kemu and evaluate Chip/Fast RAM, interpreter and JIT compatibility and performance. | Separate approval required. |
| R3 | Investigate explicit sharing of one Amiga guest address space by multiple execution contexts. | Separate approval required. |

[A3 results](../results/A3/2027-01-02-native-x86_64/RESULTS.md) ·
[A3 plan and acceptance gates](../results/A3/2027-01-02-native-x86_64/PLAN.md) ·
[Dynamic guest memory design](dynamic-guest-address-space.md) ·
[Evidence index](../results/README.md)
