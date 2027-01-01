# Architectural comparison and bounded next decision

A2 does not select or implement an elastic allocator. The strongest new
capability evidence is ordinary native accounting/lifetime, with a missing
combined reserve/back/account contract on the selected hosted system.
[Capabilities](CAPABILITIES.md), [measurements](MEASUREMENTS.md) and the
[numbered source record](raw/021-source-evidence.json) separate observations
from the conditional models below. A1's fixed create charge remains 33,931,264
bytes for a 33,554,432-byte arena; changing placement saves no total charge.

| Alternative | Established behavior | Conditional benefit | Costs / missing proof |
| --- | --- | --- | --- |
| Existing fixed arena | A1/A2 interpreter uses direct base + offset; guest frees reuse capacity; teardown recovers charge | No redesign cost; high placement relieves low pool when actually obtained | Full arena charged per context; ordinary guest frees return no arena budget; fixed capacity |
| Smaller configurable initial arena | Source permits reasoning about upper Fast region and stack, no new size tested | A hypothetical 24 MiB arena removes 8 MiB initial charge if other costs stay equal | Capacity/large-block/stack/loader/constant checks need audit and actual tests; cannot grow by moving live base; no evidence all tested workloads fit unchanged map |
| Stable sparse contiguous native view | Ordinary contiguous buffers work; independent reserve/back contract unavailable here | Could preserve direct access while charging only eligible backed regions | Must qualify ownership, page accounting, metadata, failure rollback, reclaim/lifetime and mapping time; untouched reserved bytes are not automatically free backing |
| Segmented/hybrid provider | Ordinary independent native allocations are accounted and individually reclaimable | Potential incremental Fast RAM without requiring one huge contiguous reservation | New translation and cross-boundary span contracts, JIT metadata/cache costs, possible copies; live buffer addresses cannot move; costs unmeasured |
| Buffer-specific sharing | Existing guest bytes already reach several native APIs directly | Improvements only where a measured redundant copy remains | Typed structures/endianness, retention, ownership, DMA and actual copy counts need separate study; no new saving measured |

## Quantified conditional bounds, not allocator results

The A2 synthetic payload high-water marks are 4096, 262144, 4194304 and
8388608 bytes. Their fixed native create/load charge and peak/final totals
are recorded separately, including observation overhead. These are original
workload classes, not a distribution of real application demand. Large
allocation, near-capacity, pressure, graphics, Chip DMA and JIT demand remain
unmeasured. A worst-case guest using nearly all eligible space could save
almost no backing and add mapping/translation metadata and latency.

One deliberately conservative model keeps every arena byte not reported free
by the guest as backed, including all reserved regions; releases only the
measured free heap bytes; and holds the A1 non-arena charge constant at
376832 bytes (=33931264−33554432). For each class, its **conditional** charge
is 376832 + 33554432 − guest_free_at_peak + M, where M is additional unknown
page/segment metadata, alignment loss and retained live-view backing. The
corresponding maximum model saving is guest_free_at_peak − M. M is not zero
by evidence. [MODEL.csv](MODEL.csv) computes the M=0 reference column only;
it is neither an achieved charge nor a physical-residency estimate. Free
blocks contain heap headers and may share pages with live bytes, so even all
free heap bytes cannot necessarily be reclaimed. No savings are claimed from
the native ANY/31BIT overlap or from high placement.

A smaller 24 MiB fixed arena would conditionally save 8,388,608 bytes before
other-cost changes (~24.7% of A1 fixed create charge). This is an arithmetic
scenario, not a benchmark. A source floor is ROM_END + minimum stack + one
minimum heap split; a 4/8 MiB total arena cannot preserve the current ROM map.
The current ROM ends at 0x01000000, minimum root stack is 65536 bytes, Chip
ends at 0x00200000, CIA/custom ranges and ROM are excluded from free Fast RAM.
Even a source-plausible smaller arena changes largest-block/total capacity and
stack-top observations. It requires an explicit compatibility decision before
implementation, and offers no demonstrated address-stable growth.

## Contracts a future comparison must preserve

Keep guest address identity and reserved ranges/handle namespace; guest
addresses are distinct from native pointers. A 32-bit namespace is not 4 GiB
usable RAM. Charge a common enforceable native budget before guest allocation
success; return only safely unused backing, never pages containing live heap
metadata/native references. A successful guest FreeMem is not evidence that
an asynchronous native borrower has finished. Failure paths must reconcile
metadata, page-table and backing costs without stale aliases.

Keep Chip RAM and DMA/chipset view separate from an experimental scalable Fast
provider. Preserve existing chipset size/semantics and live addresses. A
segmented design must either supply each borrowed contiguous native span
for its complete lifetime or introduce a documented owned copy; a guest
contiguous range can cross segments. Interpreter and JIT access paths, code
cache invalidation, instruction fetch, typed conversion, related tasks and
teardown cannot be assumed to inherit the fixed arena's behavior.

## Next decision and falsifiable prerequisites

Before R2, request owner review of A2's bounded evidence, residual clipboard
failure and performance gates. Minimal Execute's +15.98% estimate with a
95% interval [+8.92%, +22.99%] leaves its 10% gate INCONCLUSIVE; minimal
loading is also INCONCLUSIVE. Before accepting a placement performance
tradeoff, a separately preregistered repeat/attribution experiment should
test whether that slowdown persists and isolate its cause. A2 does not tune
away that adverse observation or accept it on the owner's behalf.
If the owner wants the smallest implementation
comparison, first agree which smaller fixed capacity/large-block contracts may
change; preregister a reversible size experiment against unchanged baseline,
including stack, ROM/holes, near-capacity failure and concurrency tests. Reject
it if any agreed compatibility contract fails or measured saving is outweighed
by accepted costs. This is a research alternative, not elasticity or automatic
permission to change the allocator.

If stable sparse elasticity is the objective, first provide the exact owned
reservation and accounted mapping contract and qualified runtime described in
CAPABILITIES. Two backed spans with selective reclaim/reestablish must pass
before an emulator prototype. If that prerequisite remains absent, a separately
authorized segmented-span experiment can evaluate translation and retained
native buffers using ordinary accounted allocations. Reject that approach if
cross-segment retained buffers cannot keep their required addresses/lifetimes,
or measured copies/steady-state cost violate preregistered gates. Neither
alternative is justified by elegance or by Linux-only uncharged mappings.

Stop here for independent review. No R2 prototype, new guest allocator,
reservation subsystem, upstream patch or PR is part of this campaign.
