# emu68k-memory

An independent research project on memory efficiency and integration between the native AROS environment and emulated Amiga 68k applications.

**Status as of 2 January 2027.** The owner accepted A3.1–A3.4. A3.5 completed nine standalone x86_64 boots and is ready for review. In the guarded experimental slot, it halved the charge per table from 8 KiB to 4 KiB and recovered the 264 KiB previously retained across 16 sparse regions. Direct TLSF placement used aligned holes too small for the previous staging request. [A3.5 results](results/A3/2027-01-02-native-x86_64-recovery/RESULTS.md) · [A3.4 results](results/A3/2027-01-02-native-x86_64-robustness/RESULTS.md)

## Motivation

The original AROS `m68kemu.library` (by Fabian Schmieder) introduced a fixed 32 MiB containment arena per emulation context. Michele Dipace (kaffeine) has subsequently expanded compatibility and developed the optional JIT. His work on native services, including the clipboard, reinforces the value of integration rather than a separate full-machine emulator.

The arena simplifies address translation and the guest allocator, but its initial size is independent of application demand. AROS is asked for 32 MiB per new context, whether the application is small or large. An application can also encounter an arena limit even when the native system has memory available. This is an allocation-contract observation, not a measured assertion about resident physical memory.

The project asks whether the guest can consume native memory as needed while keeping its own 32-bit address space, correct AmigaOS semantics and efficient interaction with native services.

## Research question

Can we reduce committed memory and fixed per-context overhead, allow guest capacity to grow according to available resources, and make host–guest memory and buffer interaction more transparent without materially degrading compatibility, execution performance or reliability?

The ambition is **pay for what is used**, not merely a larger fixed arena. Chip RAM is a special resource with hardware and DMA constraints. Fast RAM and other guest allocations are the primary opportunity. A 32-bit guest address space is not a promise of 4 GiB of usable RAM: reserved regions, pointer conventions, compatibility limits and native resource policy must all be respected.

## Research programme

| Area | Question |
| --- | --- |
| Baseline | What is allocated, committed, resident, used and reclaimed per context? |
| Address space | Which guest and host address-space invariants are required by existing code? |
| Host capabilities | Which reversible, accounted memory operations exist on each AROS target? |
| Alternatives | Can smaller arenas, lazy backing or segmented backing meet the same contracts? |
| Integration | Which buffers can already be shared, and where are copies or translations necessary? |
| Evaluation | Can an alternative improve memory use without material regressions? |

## Original and experimental AROS

| Area | Original | A3 experiment |
| --- | --- | --- |
| Capacity | The current emulator requests 32 MiB per context. | The standalone kernel fixture grows and trims virtual capacity in place, and can reserve a separate extent if adjacency is unavailable. |
| Physical backing | Native allocation and MMU primitives qualified in A2. | Commits and returns accounted TLSF pages independently of reserved capacity. In A3.5, the guarded slot returns empty table pages after synchronous invalidation and uses a direct TLSF fit without a staging allocation. |
| Native coexistence | Ordinary allocation and mixed lifetimes recovered free and largest counters in all control boots. | Same outcomes under the tested loads, including concurrent elastic callers under bounded pressure. TCG timing differences remain inconclusive. |

On standalone x86_64 in QEMU TCG, the R2 prototype held 40 MiB and
35 MiB of Fast RAM in one guest at the same time, then released both
extensions at a stable base. The original 32 MiB arena refused the first
request. This result held in both the interpreter and JIT, with and
without 192 MiB of competing native allocations. A separate pressure
test found that the elastic guest advertised a larger block than the
native allocator would supply. GNU makeinfo generated the expected
output in both modes on RAM:. The FAT fixture lacks an operation
makeinfo needs, and other application coverage remains incomplete.
[R2 comparison](results/R2/2027-01-02-native-x86_64/RESULTS.md)

The next R2 candidate backed contiguous virtual intervals with
physically distinct runs. It held the same 75 MiB guest workload in
both execution modes while the largest native hole was under 28 MiB,
then returned both extensions at the same base. The conservative guest
availability report now describes backed free space. Prospective
availability and engine-private allocations under finer fragmentation
remain open. GNU Make completed in both modes when the test fixture
provided the requested `INCLUDE:` assign.
[Scatter backing](results/R2/2027-01-02-scatter-x86_64/RESULTS.md) ·
[R3 shared guest qualification](docs/r3-shared-guest-qualification.md)

The roadmap tracks R2 completion, AArch64 replication including the
1 GiB Raspberry Pi 3B, and optional shared Amiga environments.
A4, R3 and upstream work require separate owner authorization.
[Roadmap](docs/roadmap.md) · [Evidence index](results/README.md) ·
[Revised design](docs/dynamic-guest-address-space.md) · [Research rules](AGENTS.md)

## Documents

- [Current architecture and evidence](docs/current-architecture.md)
- [R0 source-level baseline audit](docs/r0-source-audit.md)
- [R0.5 guest address-space independence](docs/r0-address-space-independence.md)
- [Research hypotheses and alternative designs](docs/research-hypotheses.md)
- [Host memory capabilities and integration](docs/host-memory-capabilities.md)
- [A2 native-reference amendment and native MMU audit](docs/a2-native-reference-amendment.md)
- [Evaluation plan and acceptance principles](docs/evaluation-criteria.md)
- [Research operating rules](AGENTS.md)

## Scope and relationship to upstream

This repository is not a replacement for `m68kemu.library`, `m68kjit.library`, Emu68, Bellatrix or Rigel. Their implementations and licenses remain their own. No implementation is copied here. Research is intended to complement upstream work and respect its architectural ownership. Results, including negative findings, will be recorded before recommendations are made.
