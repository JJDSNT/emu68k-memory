# Alternatives after native qualification

| Alternative | Supported evidence | Remaining assumption/cost |
| --- | --- | --- |
| Existing fixed arena | Native ordinary allocation charges/reclaims bytes and supports high spans; hosted fixed arena workloads pass selected contracts | Native guest/JIT comparison still blocked; unused guest capacity does not return native backing while the arena lives |
| Smaller configurable/adaptive arena | Uses established ordinary native allocation; simplest next baseline | Guest compatibility, failure behavior and real workload demand remain unmeasured natively; resizing must preserve all live addresses |
| Stable sparse contiguous native view | Native PC owned map/unmap/SMP test passes, preserving neighbouring contents; source supplies hardware mapping | Separate virtual owner, allocator-compatible page backing, reclaim synchronization, full accounting/page-table cost and alias translation unqualified; no low-cost or zero-copy claim |
| Segmented/hybrid backing | A possible fallback if no supported common virtual owner exists | Cross-segment native spans, copies, JIT/metadata/translation cost and asynchronous retention need measurement; no prototype authorized here |

Hardware mapping makes the stable sparse view worth studying. Successful
identity remapping does not establish a general reserve/commit abstraction.
Prefer the simplest provider meeting pointer stability, native budget charging
at successful guest allocation, buffer lifetime and guest reserved-range rules.
Keep Chip RAM semantics/capacity separate from possible elastic Fast RAM.
32-bit guest addresses never imply4GiB usable RAM.

The frozen hosted experiment observed32MiB arenas with synthetic payload HWM
from4KiB to8MiB and about33.9MB native create+load cost. Those are supplementary
workload/cost measurements, not native sparse-provider savings or residency.
Conditional upper bound: only reclaimable unused backing could be saved, minus
mapping metadata and engine costs; both quantities remain unmeasured for a
native provider. High placement alone saves0bytes by definition. No numeric
native performance or memory-saving estimate is substituted for a measurement.

Next falsifiable question: can an explicit supported native range owner keep
stable contiguous offsets while separately charged backing is added/released
and all live references remain valid? Fail that gate before designing a guest
allocator. Any prototype or kernel contract change requires a new owner-reviewed
campaign; stop before R2.
