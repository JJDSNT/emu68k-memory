# emu68k-memory

An independent research project on memory efficiency and integration between the native AROS environment and emulated Amiga 68k applications.

**Status: research only — 31 December 2026.** [Campaign A1 evidence](results/A1/2026-12-31-linux-x86_64-d96306948f/RESULTS.md) is available for independent review. Fixed native cost and selected interpreter contracts at native addresses above 4 GiB were measured. Clipboard failed in both arms; performance and broader compatibility remain unqualified. No elastic-memory implementation has been selected and no upstream changes are proposed.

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

## Running the research with an agent

The current work order is [A2 — native memory capabilities and placement qualification](docs/agent-execution-plan-a2.md), informed by independent review of [A1](docs/agent-execution-plan.md). Its primary question is whether stable virtual addresses can coexist with incremental, natively accounted backing. A2 hosted partial experiments are published; the [native-reference amendment](docs/a2-native-reference-amendment.md) prioritizes standalone x86_64 and AArch64 for architectural qualification. Hosted remains complementary. Native runtime qualification is pending. See [results](results/README.md) for measured A1 outcomes and subsequent evidence; follow [AGENTS.md](AGENTS.md). Owner review is required before any R2 elastic-memory implementation.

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
