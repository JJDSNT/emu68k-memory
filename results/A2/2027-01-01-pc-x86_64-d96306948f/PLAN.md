# A2 standalone x86_64 preregistration

2027-01-01 UTC. Owner Jaime Dias. Applies the native-reference amendment at
186c6f6; research merge baseline0bed3ddbef21f6dd7cdac5e88f318ab4acc2c90b.
The already completed hosted campaign remains frozen and supplementary.
No hosted memory capability or limitation is transferred to this target.

Source/OS/module: d96306948f915be86de7628784408d8e57e6074c, unchanged original
A1 source snapshot reused read-only; Moira1efd69467ca13b27b2fb40febd5cb31dbecdea5f.
Target pc-x86_64 SMP, configured from source with existing GCC10.5/binutils2.32
toolchain of the central hosted pair. This is an experimental standalone build,
not a prequalified standalone pair. The selected x86_64 source default is10.5.0.
Do not rebuild the toolchain, promote a pair, modify another agent's tree,
change global memory policy or implement reserve/backing/allocator machinery.

## Gates in order

1. Record source facts for MMU mapping, native allocator selection, page API
   initialization, virtual range ownership, translation, accounting and cleanup.
   Public reserve ownership must be established before any common-window probe.
2. Recheck central references and runtime tools. No qualified native pair was
   found on resume; QEMU x86_64 is installed, KVM unavailable. Attempt one bounded
   own build using the existing compiler and original target-specific OS/SDK
   objects; no substitution of the hosted kernel or another agent's image.
3. Qualify an isolated QEMU TCG standalone boot, exact artifacts/configuration,
   native Exec/DOS and original C/C++ smoke where feasible. This does not promote
   a general reference image. If build/boot fails, retain logs and report BLOCKED
   with smallest missing prerequisite and measured build cost; no fabricated run.
4. Only on a valid native boot, ordinary AllocMem/FreeMem checks: ANY/31BIT,
   4096/65536/1048576 bytes, five pilot then30cycles/condition, plus two independent
   65536-byte block lifetimes. Verify initialization, marker bytes, stable live
   views, actual spans and complete ANY/low recovery; record unsupported page
   statistics asNA. No allocation beyond half observed native free pool.
5. Existing upstream smpmmap test may run unchanged against its own identity-
   mapped allocated memory only after native allocator/identity-map source and
   SMP runtime prerequisites hold. Keep map success, neighbouring live data,
   page-table retention, synchronization and teardown separate from reserve/
   incremental backing. No deliberate access through an unmapped address.
6. Reserve/back/reclaim/reestablish only if all supported ownership, backing,
   initialization and accounting contracts exist. Stop at the first missing
   prerequisite; UNAVAILABLE is scoped source evidence, BLOCKED a missing runtime.
7. Native real JIT placement is independent: only use original standalone gating
   and a matching active engine, fixed32MiB arena and sole A1 placement delta.
   Confirm actual engine activity and native span before claiming any pass.
   Hosted clocks/timing thresholds are not imported. If suitable native engine
   or clock cannot be qualified in the budget, preserve BLOCKED/NOT RUN.

## Bounds, exclusions and stop

One owned build at .work/a2-native-x86_64-codex; frozen A1 source is a read-only
input. Register before creation/build/run under the central lock. Up to2compiler
jobs, 10GiB workspace, build phase wall limit3600s, at most one QEMU with768MiB
and2vCPUs, TCG explicitly reported, per-boot300s and at most5qualification boots
before recording a blocker. Central disk check before build/run; stop below
1GiB host MemAvailable or on budget failure. Build only prerequisite modules/
commands/tests, no full toolchain or unrelated applications. A partial boot is
not a native memory measurement. Expected cost30–60min and severalGiB is an
estimate, not measured cost; collect actual elapsed and storage.

All raw attempts, commands, hashes, target configuration, allocator/page state,
failures, costs and cleanup survive. Produce the A2 artifact contract and H1–H5
scope. Native architectural comparison uses native source/runtime evidence first
and labels hosted observations supplementary. Preserve A1/hosted checksums.
Publish before review; stop before R2 or any production/upstream change.

## Source-input preparation amendment, before any native measurement

Native build012 showed missing generated security catalog definitions: the A1
snapshot intentionally has uninitialized catalog submodules. Keep it read-only.
Create one registered owned native source clone at the same exact revision,
using A1 objects as read-only seed, and initialize only needed pinned catalog
sources and the pinned Moira input. No datatype-test binaries/proprietary assets
or implementation patch. Reconfigure the existing owned native build against
the complete native source; record source/blob identity and changed path.
This is a build prerequisite, not a new memory design or changed baseline.
