# emu68k-memory

An independent research project on memory efficiency and integration between the native AROS environment and emulated Amiga 68k applications.

**Status as of 2 January 2027.** A3 demonstrated independent virtual reservation and elastic backing in a private PC SMP kernel fixture. The results are ready for owner review. The accepted A2 evidence from standalone x86_64 and AArch64 remains the baseline. [A3 results](results/A3/2027-01-02-native-x86_64/RESULTS.md) · [A2 results](results/A2/2027-01-01-native-elastic-primitives/RESULTS.md)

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

The bounded A3 experiment on native x86_64 demonstrated reservation without equivalent physical backing, accounted TLSF backing, in-place growth and trim, and a separate extent when adjacent addresses were occupied. Functional results are ready for owner evaluation. Performance, concurrency, and resource costs are qualified only to the scope described in the report. [Roadmap](docs/roadmap.md) · [A3 results](results/A3/2027-01-02-native-x86_64/RESULTS.md) · [Revised design](docs/dynamic-guest-address-space.md)

A1 and A2 remain the evidence base. Standalone x86_64 and AArch64 are the architectural reference, with hosted results providing complementary evidence. Follow the research operating rules. Kernel implementation, R2 and upstream PRs require separate owner authorization. [Evidence index](results/README.md) · [A2 work order](docs/agent-execution-plan-a2.md) · [Native-reference amendment](docs/a2-native-reference-amendment.md) · [AGENTS.md](AGENTS.md)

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
