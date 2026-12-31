# A2 preregistration

Date: 2026-12-31 UTC, before A2 native qualification. Work order:
[agent-execution-plan-a2.md](../../../docs/agent-execution-plan-a2.md).
Research baseline: `9e07557cc61132d8f1455d802b34540dfa8b0108`, clean main.
Owner: Jaime Dias. Executing agent: Codex. No delegation requested.

## Frozen inputs and preservation

Prefer A1's selected module `d96306948f915be86de7628784408d8e57e6074c`,
Moira `1efd69467ca13b27b2fb40febd5cb31dbecdea5f`, qualified hosted pair
`2026-12-22-d02e9b6ff6-gcc10.5` (OS/SDK
`d02e9b6ff6995d89244e7621ce4c677b41a05307`). Resolve once and record hashes.
Existing A1 source, objects and baseline/candidate modules may be reused as
read-only inputs after hash checks; build new original observers in
`.work/a2-codex`. No A1 script that rewrites evidence will be run.
A1 result subtree Git tree before A2: `94e8e780fdee04133216d6df7e8a8ab43677e528`.
Verify it remains unchanged at closure and verify its existing checksum list
read-only. This is a new results directory and independent evidence chain.

No new full AROS build/toolchain, target promotion, external proprietary guest
asset, production memory manager or upstream change is authorized. Record
source/image mismatch as in A1; qualify only tested contracts. Use the original
P1 one-line allocation policy only for placement comparisons, retaining fixed
33,554,432-byte guest arenas and clearing/layout/accounting.

## A2.1 primary capability work

First inspect the public interfaces, selected implementations and image-source
blob identity. Inventory hosted/native x86_64/AArch64 separately. A source-backed
absence of a supported primitive is UNAVAILABLE; absence of a suitable runtime
is BLOCKED. Do not infer one target's support from another.

Probe ordinary native AllocMem/FreeMem first: ANY and 31BIT pools, requests
4,096/65,536/1,048,576 bytes, five pilot then 30 repeated cycles where feasible.
Verify initialization, stable addresses while live, adjacent byte continuity
inside the owned allocation, independent allocation lifetimes and complete
budget recovery. Distinguish these ordinary allocations from reserving a common
virtual view. Read supported page statistics; failed queries produce NA.

Reserve/back/release/reestablish progression starts only if source establishes
an appropriate native ownership/accounting contract. Stop that progression at
the first missing operation. In particular, do not call hosted KrnAllocPages
as an accounting bypass, force fixed host mappings, access unmapped memory,
free part of a block lacking such a contract, or change global memory policy.
No Linux-only memory analogue is planned. Native allocator calls, flags, spans,
general/low counters and any supported page counters are separate fields.

## A2.2 placement and timing

Identify/calibrate a monotonic clock on the actual native target. Prefer a
documented AROS timer when adequate; a supported hostlib clock read may be
used for measurement, with explicit host ABI/source provenance and overhead.
Clock calls do not qualify host memory primitives. Calibrate frequency,
minimum positive increment, zero/backward reads and grouped call overhead.

Baseline-only pilot: five independent boots, measure native context creation,
loading, guest execution, native service operations and teardown separately
where possible. Group short operations if needed, documenting the grouping.
Freeze definitive operation counts, numerical noninferiority margins,
uncertainty method and exclusion rules in a dated amendment **before A2
candidate timing**. Aim for 30 paired independent boots per arm, alternating
or deterministically randomized order. If adequate measurement is impossible,
leave performance unqualified. Retain failed runs and do not invent precision.

JIT, matching Kaffeine chipset and AArch64/big-endian qualification require an
already suitable owned/qualified environment. Inspect the central inventory
and relevant references read-only. Do not override platform gating or build
new infrastructure merely for optional coverage. Record concrete blockers and
continue A2.1/A2.3.

## A2.3 integration and demand

Clipboard: first a documented native unit-1 transaction (never the user's
unit 0), then comparable original guest transactions with operation-by-operation
status, actual bytes and explicit success/failure cleanup. Five repetitions
per arm when feasible. Preserve A1 failure and sources; distinguish fixture
defects, service unavailability and bridge defects. Correct an original test
fixture only with recorded evidence and retest both arms; do not fix m68kemu.

Demand: original workload classes for a light utility, deterministic CPU/native
I/O, and larger memory/fragmentation/reuse operations; retain licenses/provenance
and label them synthetic rather than representative real applications. Initial
payload peaks: 4,096, 262,144, 4,194,304 and at most 8,388,608 bytes, bounded by
actual guest capacity. Record successful live requested high-water bytes,
guest free/largest/total, native initial/peak/final accounting and release
phases. At least five repetitions of feasible conditions. Document existing
direct buffer paths, representation/lifetime constraints and high-value future
sharing contracts; no new sharing implementation.

## A2.4 interpretation and gates

Compare fixed, smaller/adaptive, sparse contiguous and segmented/hybrid designs
using observed data and separately labelled conditional models. Preserve guest
reserved ranges/handles, pointer lifetime, native charging on success and Chip
RAM semantics; never assume 4 GiB guest RAM. State the smallest missing native
primitive and a falsifiable next experiment. No design is selected by elegance
or by moving cost to high memory.

PASS requires the specifically observed contract, matching expected data and
accounting/lifetime; FAIL retains discrepancy; INCONCLUSIVE retains insufficient
evidence. BLOCKED/NOT RUN and UNAVAILABLE capability are explicit. Host clocks,
host unit tests, process RSS and native budget counters have distinct scopes.
All missing measurements are NA, not zero. Timing gates cannot be changed after
candidate results. Include H1–H5, failures, costs and what was not demonstrated.

## Resources, evidence and stop

At most one 768 MiB hosted run at a time, no fixed ports/TAP, Xvfb automatic
display only if needed. At most two compiler jobs; new workspace budget 2 GiB,
existing A1 inputs remain read-only. Central disk check before build/run, no
lowered floors. Stop if host MemAvailable <1 GiB or planned native live demand
exceeds half native ANY free. Ordinary capability allocations at most 4 MiB
live. Per-boot timeout initially 180 s; may be raised only by dated pilot
amendment. Retain logs after interruption and stop dependent work on failed
gates, while continuing independent items. No interference with other agents.

Publish PLAN, ENVIRONMENT, REPRODUCE, RESULTS, CAPABILITIES, DESIGN-COMPARISON,
raw logs/data, original scripts, relevant deltas, verdicts and checksums. Use
UTC run IDs, exact hashes/configurations and documented byte/time/counter
scopes. Commit prerequisites before qualification and checkpoints thereafter.
Update results index, push only this research repository and verify remote
readback. Stop for independent owner review before R2.
