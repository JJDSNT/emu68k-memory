# Current architecture and evidence

Date: 2026-12-31. Status: source inspection, not runtime qualification.

## Provenance

The [upstream README](https://github.com/aros-development-team/AROS/blob/master/rom/m68kemu/README.md) attributes the original library to Fabian Schmieder. The [introduction commit of 19 August 2026](https://github.com/aros-development-team/AROS/commit/e814f2e0ead584bebc84d6ab16142f8ceef5a65d) already describes a 32 MiB containment arena, first-fit heap, Moira interpreter and native API bridge. Michele Dipace (kaffeine) extends this compatibility environment and has developed the optional JIT, as described in his [manifesto](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/docs/kaffeine/MANIFESTO.md) and [JIT case study](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/docs/kaffeine/jit-case-study.md). The work is complementary, not evidence that the original implementation or its tradeoffs were chosen by Dipace.

## Inspected reference revision

The following observations use kaffeine1/kaffeine commit [15e74446d80d7adb51dac079f53a82dde0ae94dd](https://github.com/kaffeine1/kaffeine/commit/15e74446d80d7adb51dac079f53a82dde0ae94dd), dated 30 December 2026. It is a development reference, not an assertion that every change is merged upstream.

| Observation | Source |
| --- | --- |
| A new context requests 32 MiB via native AllocMem, using MEMF_CLEAR and MEMF_31BIT. Its stack and heap are derived from the arena. | [m68kemu_memory.c:28–114](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/m68kemu_memory.c#L28-L114) |
| A guest address is ordinarily an offset from the context's host base. Native objects may instead be represented by handles or shadow structures. | [INTERNALS.md:28–75](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/INTERNALS.md#L28-L75) |
| Guest heap has Chip and Fast regions with free-list and MemHeader semantics; internal and guest frees are distinguished, and native I/O may pin an allocation. | [INTERNALS.md:139–192](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/INTERNALS.md#L139-L192) |
| The optional engine receives a memory map and callbacks; it does not own the private context layout. | [ENGINE.md:17–28](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/ENGINE.md#L17-L28) |
| The native clipboard bridge supports transactions; hooks and deferred posting remain unsupported in the inspected revision. | [README.md:325–342](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/README.md#L325-L342) |
| An optional chipset receives the program's low address memory and negotiates its Chip RAM size during initialization. | [CHIPSET.md:86–113](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/CHIPSET.md#L86-L113) |

A context is not necessarily one native task: related guest tasks can share its memory and lifetime. This is application compatibility, not an assertion of security isolation equivalent to a full VM or OS container.

## Consequences to investigate

- The native reservation is independent of demand; unused portions inside the guest heap remain part of the arena. The difference between allocated capacity, native allocator accounting, backing pages, and RSS must be measured.
- The upper bound and fixed placement are convenient for direct addressing, but a larger or sparse arena changes assumptions: reserved addresses, native handles, stack placement, heap metadata, pointer translations, and scans.
- In particular, [M68KEmu_AutoOpenLibs](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/m68kemu_memory.c#L1839-L1855) scans the arena. Simply increasing the constant is not a valid elasticity design.
- The optional JIT's [documented memory policy](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/workbench/libs/m68kjit/README.md#L202-L236) grows translation storage on demand, but also holds metadata proportional to the size of the guest memory map. Its costs are separate from guest RAM.
- Guest addresses are not host pointers. Native objects and shared buffers require explicit representation, ownership and lifetime rules.

## Address-space reference

[Bellatrix](https://github.com/JJDSNT/bellatrix) and [Emu68](https://github.com/michalsc/Emu68) serve as architectural references. Bellatrix runs a whole AROS/m68k environment over the translated ISA; it is not the same as multiple guest contexts inside native AROS. Emu68's author describes the classic AmigaOS lower-half address constraint [here](https://www.patreon.com/michal_schulz/posts/back-at-posting-161084132). Preserve the existing guest special regions and establish usable capacity against the target software; 4 GiB of address space is not 4 GiB of usable classic RAM.

No implementation choice, resident memory measurement or compatibility gain has yet been demonstrated.
