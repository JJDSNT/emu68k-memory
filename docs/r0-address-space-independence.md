# R0.5 — guest address-space independence

Date: 2026-12-31. Status: focused source audit and preregistered experiment design; no runtime qualification, allocator modification or implementation choice.

## Question

Does a 32-bit guest address require a low native address, or does the existing implementation merely require a stable, contiguous native virtual view? These are independent properties. Establish address-placement independence before changing the guest heap, arena capacity, or backing strategy. This isolates a small, falsifiable hypothesis (H5).

## Findings

Source baseline: AROS upstream [d96306948f915be86de7628784408d8e57e6074c](https://github.com/aros-development-team/AROS/commit/d96306948f915be86de7628784408d8e57e6074c). Kaffeine development evidence is explicitly labelled.

| Evidence | Interpretation |
| --- | --- |
| The [original constructor, August 2026](https://github.com/aros-development-team/AROS/blob/e814f2e0ead584bebc84d6ab16142f8ceef5a65d/rom/m68kemu/m68kemu_memory.c#L20-L40) already requests MEMF_31BIT, as does the [current constructor](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_memory.c#L28-L77). | This is not a newly introduced JIT or chipset requirement. The original intent for the flag was not established. |
| The [translation helpers](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_intern.h#L758-L820) use a native pointer plus guest byte offset; inverse conversion subtracts the native base. | The arithmetic itself is independent of the numerical native base on a 64-bit platform, provided the entire referenced native span is representable and the pointer belongs to that context. No need for page translation merely to relocate the arena. |
| The [native-object representation](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/INTERNALS.md#L60-L80) distinguishes guest offsets, native handles, and shadows, and documents explicit pointer-return translation for low-address native platforms. | Existing integration already separates address domains in important cases. Audit ABI conversion and pointer-return semantics across placements; arithmetic alone is not proof that every bridge works. |
| The [engine map](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_engine.c#L124-L128) carries native base, guest span, ranges and generation. | A stable contiguous native virtual view is a natural candidate for retaining this contract; a segmented provider changes it. Verify JIT independently. |
| [Moira CPU memory path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_moira.cpp#L1266-L1343), [native DOS buffer path](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_thunks.c#L3319-L3336), and [device request translation](https://github.com/aros-development-team/AROS/blob/d96306948f915be86de7628784408d8e57e6074c/rom/m68kemu/m68kemu_devices.c#L139-L165) rely on direct native views. | Contiguity, range validity and buffer lifetime matter independently of placement. Preserve direct spans, including across backing-page boundaries. |
| Kaffeine's [chipset boundary](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/rom/m68kemu/CHIPSET.md#L86-L113) gives the chipset a native RAM view at guest zero and a negotiated Chip RAM size (maximum offered: 2 MiB). | Preserve that low *guest* range and stable view; it is not evidence that native memory must be below 2 GiB. Qualification against the chipset is separate. |

A textual inventory (number of lines mentioning `ctx->mem`, excluding headers and generated code, in just five selected upstream files) yielded 6 in m68kemu_memory.c, 223 in m68kemu_thunks.c, 15 in m68kemu_moira.cpp, 41 in m68kemu_devices.c, and 1 in m68kemu_engine.c. These 286 lines are neither unique accesses nor defects nor a complete inventory. They indicate that a noncontiguous *native virtual* view is more invasive than moving a contiguous view. A full inventory must include generated bindings and external engines before selecting segmented memory.

The guest handle namespace starts at 0x7F000000 in this revision. A larger guest range needs explicit treatment of this namespace and all other reserved ranges; neither high native placement nor 32-bit addresses imply 4 GiB usable guest RAM.

## Separate the three design axes

1. Native placement: low-address arena versus an arbitrary suitable 64-bit native virtual address.
2. Guest capacity: fixed 32 MiB versus a compatible larger/elastic guest range.
3. Backing lifetime: full native allocation versus accounted incremental backing with reclamation.

A stable contiguous native virtual view need not have contiguous physical backing, on a host with the appropriate mapping facilities. Native CPU translation can preserve base-plus-offset without an extra software page lookup in every guest access. This does not establish a portable AROS capability or that mapping and page costs are zero. A software segmented provider can operate without such a native reservation, but needs explicit contiguous buffer semantics and an engine strategy. Keep both as candidate designs.

The Kaffeine [JIT memory documentation](https://github.com/kaffeine1/kaffeine/blob/15e74446d80d7adb51dac079f53a82dde0ae94dd/workbench/libs/m68kjit/README.md#L202-L236) reports five bytes per 4 KiB page of program memory per domain and one per CPU. At one CPU, that formula alone gives 48 KiB for a 32 MiB map and 3 MiB for a 2 GiB map. These are arithmetic projections, not measured overhead or proposed usable guest sizes. A large virtual range can therefore still cost metadata proportional to declared capacity; measure separately before calling it pay-for-use.

## P1 — native placement experiment (not executed)

After establishing the R0 runtime baseline and a reproducible 64-bit AROS environment, use the pinned upstream revision above for the first interpreter-only, no external chipset comparison. Create an experimental variant in an isolated research workspace, changing only native arena placement policy; keep guest capacity, zeroing, heap, stack, API and workload identical. Do not modify upstream or other repositories.

Compare the original low-address policy with unconstrained native placement. Record actual base and end for every run. Where the target supports an accounted allocation in the desired range, classify whole arenas below 2 GiB, between 2 and 4 GiB, and entirely above 4 GiB separately. Unconstrained allocation may still return low memory; such a run does not qualify high placement. If a placement cannot be obtained through legitimate native accounting, mark it unavailable, rather than simulate success or bypass AROS accounting.

Evidence and gates, before tests:
- Same deterministic guest-visible results: heap allocations, free/largest/total accounting, loaded code and data (including relocations), stack, related guest tasks, native library calls, pointers to guest buffers, native handles, shadows, file I/O and clipboard operations supported by the baseline.
- Same data and ownership semantics for native buffers throughout supported synchronous and asynchronous operations, same successful context teardown and native allocator accounting; no additional payload copies.
- No new failures or materially relevant performance regression. Measure interpreter execution, native service round trips, creation and teardown separately. Repeat paired runs, retain raw timings and noise; specify numeric noninferiority margins with pilot evidence before definitive measurements rather than assert equivalence from a small sample.
- Report general and low-address pool accounting separately; P1 is not intended to reduce the 32 MiB per-context allocation.
- Only after interpreter evidence: rerun with the matching JIT and, independently, Kaffeine's chipset integration at its pinned development revision. Do not mix source configurations or claim other targets qualified. Repeat on AArch64 and other supported hosts as feasible.

P1 accepts only the tested placement independence for the tested contracts; it does not establish paging, elasticity, native MMU portability or 4 GiB compatibility.

## P2 and P3 — subsequent investigations

P2: qualify host reserve/map/release/accounting operations by platform without changing the guest heap. Identify page granularity, address stability, physical backing accounting, synchronization, and recoverable failure. Compare reserved virtual bytes, committed native bytes and resident bytes; they are not interchangeable.

P3: evaluate incremental Fast RAM backing while preserving the guest allocator's success contract and all live native references; a successful guest allocation must have accounted backing unless an alternative semantic contract is explicitly established. Track native views retained by devices, chipset and engines. Heap metadata itself needs backing. Reclaim only when ownership permits; do not reclaim an entire page containing another live allocation. Compare a contiguous sparse view, a smaller fixed/adaptive arena and a segmented/hybrid provider against the original. Preserve Chip RAM contracts.

## Conclusion

Native-address independence is a plausible, separately testable architectural property, not a demonstrated guarantee. The translation arithmetic supports it; the entire system has not been qualified. The original arena's low placement, virtual contiguity, fixed size and backing lifetime are different constraints. Test them one at a time. No change to AROS, Rigel or Kaffeine has been made.
