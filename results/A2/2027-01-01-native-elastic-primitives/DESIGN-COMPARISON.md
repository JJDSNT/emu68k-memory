# Alternative matrix and required changes

Experimental conclusions are labelled below. A proposal is not a demonstrated
provider. All alternatives preserve the existing guest reservations/handle/MMIO
rules;4 GiB logical addressability never means4GiB usable guest RAM.

| Alternative | Demonstrated / hypothetical | Stability and4GiB without equivalent RAM | Costs and limits | AROS changes | m68kemu / engine changes |
| --- | --- | --- | --- | --- | --- |
| Original fixed 32 MiB arena | Existing design/source; selected earlier workloads. No new native emulator workload comparison here | Stable base and native spans for lifetime; no elastic capacity or sparse4GiB | Full selected arena charged at creation; guest FreeMem does not release native arena backing | None for baseline | None for baseline; any4GiB extent requires size/endpoint audit |
| Smaller configurable or demand-sized initial arena | Ordinary native allocation primitives proven; smaller native emulator arena not tested | Stable while alive; cannot promise growth without moving base or adding a translation/reservation mechanism | Simpler, may reduce unused upfront capacity; hard cap/compatibility and real demand unknown | None | Make initial layout/stack/heap/cap configurable; validate workloads and failures. This alone is not elasticity |
| Physically allocated window plus donor aliases (experimental control) |140 cycles/target, including35distinct replacements, PASS | Stable native offsets/contiguous CPU view; window itself remains physically charged; cannot economically reserve4GiB on these VMs | Window allocation plus donors/padding plus retained tables; proves primitives but does not produce sparse-memory savings | None for tested private owned blocks | Not integrated; not proposed as a production provider |
| Independently reserved sparse contiguous native window | Mapping/reclaim pieces proven; reservation and full provider NOT RUN | Could preserve base+guest-offset and CPU native spans.4 GiB numerically fits measured native VA modes; ownership unproved | Native backing only for committed allocations plus metadata/JIT cost, if supported. Page-table retention, holes, alignment, SMP/rollback and DMA remain obligations | Supported global virtual reserve/release owner; alias-aware translation/DMA contract where used; qualify/bound metadata and synchronization. Ordinary accounted donor blocks already exist | Track backing/live bytes, pin native spans, define holes, invalidate remapped code, preserve loaders/stack/Chip RAM/reservations; version size/endpoints for4GiB |
| Segmented/banked logical guest memory | Independent native block accounting/release proven; guest translation provider NOT RUN | Guest numeric addresses and live per-block native pointers can remain stable; a crossing span is not inherently native-contiguous.4 GiB logical map need not allocate4GiB payload | Lookup/cache/metadata and code-generation cost per access; boundary cases and copies/pins for native spans; fragmentation. No negligible-cost claim | None for basic accounted blocks and software translation; optional alias-window acceleration would inherit the reservation gap | Replace direct translation in interpreter/JIT/native bridges; validate whole spans and reverse translation; per-allocation/extent lifetime, guest fault semantics and size/endpoint audit |
| Hybrid fixed Chip RAM + elastic Fast RAM | Architectural composition only, not implemented | Keeps existing dense Chip RAM/native device views while Fast RAM uses either sparse or segmented representation | Fixed Chip RAM floor plus selected Fast RAM provider costs; may localize compatibility work but adds policy/boundaries | None for segmented Fast RAM; sparse variant requires the same native range owner | Preserve chipset/DMA semantics; route Fast RAM allocation/access separately, update JIT/bridge spans and capacity policy |

## Costs supported by data

The control owns24KiB of window plus24KiB donor blocks initially; the replacement
witness raises the maximum owned blocks to60KiB for an8KiB mapped payload view.
After unmap, FreeMem returns12KiB per released donor, while the 24 KiB window stays
charged. First split retains8KiB/boot on both architectures. Thus ordinary remap
over physically preallocated ownership is **not** evidence of net memory savings.
The successful native JIT probe's executable cache grows1MiB→2 MiB over a64KiB
guest byte array; engine costs must remain visible in any capacity comparison.

Native operation ticks are retained with calibrated prior timer context, but
QEMU TCG, distinct guests/CPU models and very small samples do not select a
performance winner. See [analysis](analysis.json) for descriptive medians/ranges.
No native representative application HWM, whole-provider benchmark, residency
measurement or zero-copy/copy-reduction comparison was fabricated.

## Conditional models, not measurements

For a4GiB logical map with 4 KiB software pages there are1048576page entries.
A flat8-byte native pointer array would cost8MiB before payload. A10/10/12
two-level split would use an8KiB root plus8KiB per populated4MiB guest region,
assuming8-byte entries and no extra metadata. These are arithmetic models,
not an implemented provider or a speed result.

For a native 4 KiB page-table view, a fully populated4GiB region needs2048leaf
tables at512entries/table. Each4KiB table currently obtains an8KiB raw allocation
for alignment, so that implementation choice would be16MiB of leaf allocations
if every 2 MiB region requires a split, plus upper tables. Sparse use touches only
some regions;2 MiB blocks and existing tables change the cost. This is conditional
source-derived accounting, not a4GiB experiment. The engine's current one-byte
per 4 KiB page metadata would be1MiB at4GiB if its size interface were extended;
other engine/index/code costs are additional.

## Decision to review

There is no evidence-based winner yet. A sparse native window has the smallest
conceptual change to the current base-plus-offset fast path, but lacks a usable
global range owner and full native interoperability. A segmented/hybrid provider
can build on existing accounted allocations without that AROS service, at the
cost of changing accesses and native spans. Smaller initial arenas remain the
simplest comparison baseline and may be sufficient for some workloads.

Before R2, choose explicitly whether to qualify a native reserve/release contract
in a separate AROS research task or to compare segmented/hybrid costs. A future
test must falsify pointer/capacity/ownership claims on collisions, live pins,
OOM/partial mapping, code-cache invalidation or unreconciled payload/metadata.
Do not substitute a private hardcoded high virtual address or silently convert
TLSF to another memory manager. No implementation follows automatically from
the positive primitive results.
