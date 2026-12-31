# A1 preregistration

Frozen 2026-12-31, before experimental qualification. Campaign ID:
`2026-12-31-linux-x86_64-d96306948f`. Owner: Jaime Dias; executing agent: Codex.

## Baseline and identity

Research repository starts at `cfb30be` on `main`, initially clean. Selected
upstream AROS revision: `d96306948f915be86de7628784408d8e57e6074c`.
Use an isolated local source checkout, build and writable image layer under
`.work/a1-codex`; existing user worktrees are read-only discovery inputs.
The selected commit is present in a local AROS object database. No source
fallback has been selected. Configure for `linux-x86_64`, Moira, JIT disabled,
no external chipset. Resolve the central qualified hosted pair once:
`2026-12-22-d02e9b6ff6-gcc10.5` (image source
`d02e9b6ff6995d89244e7621ce4c677b41a05307`). Source/image compatibility must
be established for an overlay; existence of this SDK is not a runtime pass.

## Intended evidence and sequence

1. A1.0: capture exact host, toolchain, sources and configuration; locate and
   run existing host tests, labelled separately; build only necessary targets;
   establish genuine guest execution in an isolated hosted AROS image.
2. A1.1: warm no-guest control and B01–B07 from the execution plan, measuring
   before/create/allocate untouched/touch/free/teardown where feasible. Start
   with five pilot repetitions. Contexts must have distinct verified identities;
   related tasks must be labelled as sharing a context. Sizes initially 4,096,
   262,144 and 4,194,304 bytes, subject to actual guest availability. Scaling
   1, 2, 5, 10 only while the safety limits below hold.
3. Freeze a definitive design after the baseline pilot. Aim for 30 independent
   paired repetitions for feasible priority contracts. Before candidate timing
   observations, preregister numeric materiality margins and uncertainty method
   in a dated amendment. Without that amendment, no definitive performance pass.
4. A1.2: only after usable baseline evidence, remove only the arena's native
   low-address placement constraint. Keep 33,554,432 bytes, clearing, allocator,
   guest layout, engine and workloads unchanged. Save the exact delta against
   the selected SHA. Record actual half-open base/end per context and classify
   whole spans below 2 GiB, 2–4 GiB, above 4 GiB and straddling separately.
   Accounted allocation only; a low result in the unconstrained arm cannot pass
   high placement. Compare output bytes, loading/relocation, stack, pointer
   round-trips, handles/shadows, native buffers and supported async completion.
5. A1.3: JIT/chipset only if interpreter evidence is meaningful and the pinned
   matching configuration exists. Inventory reserve/map/unmap/accounting APIs
   from exact source; do not replace AROS evidence with Linux analogues.

## Measurement contract and gates

Use the execution plan's run schema; unavailable numeric values are empty,
never zero. Record commands, UTC times, exit status, failures and skips.
Native general and low counters may overlap: never sum them. RSS is host
process scope, not per-context physical memory. Native requested bytes are
neither RSS nor a complete overhead measurement. Times require named phases
and a documented clock; build/setup duration is never guest execution time.
All supplementary host tests are outside the AROS runtime workload sample.

A1.0 blocks runtime claims if a genuine runtime cannot be obtained. A1.1
qualifies only measured, stable contracts. A1.2 requires equivalent tested
outputs, no unexplained new failure, correct accounting/lifetime and no new
payload copy. Verdicts: PASS, FAIL, INCONCLUSIVE, BLOCKED, NOT RUN. Services
unavailable at baseline are not passes. Preserve inherited failures rather
than silently repairing them. No exclusions from definitive samples without
recorded reasons and retained raw data.

## Resource bounds and exclusions

Run the central disk check before every build/test, without lowering floors.
Maximum campaign build footprint 10 GiB; two compiler jobs; one hosted VM at a
time, initially 512 MiB provision, at most 1 GiB; max 10 arenas (335,544,320
requested bytes). Do not scale above 50% of observed native free memory or
below 1 GiB host MemAvailable. Bound individual commands/runs with timeouts.
Do not alter shared networking, fixed ports, user trees, reference images or
central pairs. No external proprietary guest binaries. No upstream PRs or
source publication outside this research repository. No elastic/segmented
backing, guest capacity, clipboard, chipset, ABI or address-namespace changes.

Publish blockers and unaffected evidence even if runtime qualification stops.
Commit this plan and environment before qualification, then publish final
artifacts and verify the remote commit. Stop and request owner review before
any R2 implementation.

## Amendment 1 — 2026-12-31, before builds or runtime qualification

The complete selected source and its pinned Moira submodule are now available.
Build the standalone module directly with the qualified SDK wrappers and the
selected revision's `genmodule` and module file list. This avoids rebuilding
unrelated OS components. No AROS configure invocation or new OS image is claimed:
the test configuration is explicitly **d96306948f module on d02e9b6ff6 hosted OS**.
Record source/image compatibility limitations; a successful build alone does
not establish ABI compatibility. The baseline module has no source changes.
Build/test existing host fixtures separately in an owned output directory.
Only Moira is needed among source submodules; unrelated binary fixture and
catalog submodules are excluded. Fetch failures and an interrupted inefficient
partial checkout are retained as setup evidence, outside workload samples.

## Amendment 2 — 2026-12-31, after initial B01 pilot, before internal probes/P1

RunFile returned 42 in 5/5 runs. The hosted display failed to initialize and
the bootstrap exited 1; preserve this baseline issue. Continue with the real
AROS emergency-shell runtime, qualifying only unaffected contracts. EClock
reports 200 Hz (5 ms ticks); no sub-tick timing or definitive performance
noninferiority claim will be made. No candidate timings have been observed.

To observe actual identities and lifecycle phases without altering the
emulator, build an original native test executable linking the same module
objects and including the pinned `m68kemu_run.c` to call its unchanged common
setup function. Its contexts use the real opened library base. This is an
internal-API runtime fixture, distinct from RunFile API evidence. Record the
build and private entry path; do not imply full loader/API equivalence.
An original relocatable guest will allocate, touch and free, pausing with
Exec Wait between phases while the native controller samples allocator and
guest counters. Keep the same harness and object flags in both arms. Explicit
pauses and observer costs exclude these timings from execution benchmarks.
Use five pilot repetitions for feasible lifecycle workloads, then account for
remaining contracts individually. Native internal heap-only probes, if used,
must be labelled rather than counted as guest execution. Preserve B05/B07
as unqualified unless genuine related guest tasks/services can be exercised.

The selected image may expose only low native RAM. If the unchanged and
unconstrained policies both produce low arenas, classify only that span class;
high placement and H5 remain untested. Do not force host mappings or increase
provision to manufacture a high-placement result. The 30-pair performance
target remains conditional on a meaningful comparator and suitable timer.

## Amendment 3 — 2026-12-31, before any candidate build/run

The initial observer requested native signal bit 16, which was already in use.
This is a fixture failure, not an emulator failure; preserve run 021 and fixture
version in commit `c103297`. Version 2 allocates a free native signal and passes
its mask through guest data. No emulator change. The initial 512 MiB pilot
already observed distinct 1/2/5 contexts and the 10-context safety skip.

Source inspection identifies a supported high-memory route: the hosted
bootstrap has `LOWMEMSIZE = 512 MiB` and provisions additional configured RAM
as a separate native pool; the Unix kernel registers it as Fast RAM at higher
priority without MEMF_31BIT. Add a **768 MiB configuration**, within the
original 1 GiB bound, and repeat baseline before candidate. This amends the
earlier conservative decision to stop at the all-low 512 MiB configuration:
the route is a documented bootstrap/native allocator path, not a forced host
mapping or accounting bypass. Keep 512/768 results separate. Both comparison
arms use identical 768 MiB provision. No source, target or memory design change.
Actual placement still decides the class; allocator exhaustion is a result.

P1's sole emulator delta remains removal of MEMF_31BIT from the main arena.
Use the same fixed fixture v2 for both arms. No numerical performance margin
is introduced: with quantized phase timings and no isolated native-transition
timer, definitive performance qualification remains NOT RUN, regardless of
functional results. Five pilot repetitions are exploratory evidence only.

## Amendment 4 — 2026-12-31, before additional integration fixtures

After both v2 interpreter arms passed, add original independent functional
fixtures for B05 (CreateProc child sharing an allocation and delayed child
exit), B06 (deterministic CPU/stack and exact 256-byte DOS write verification),
and B07 (clipboard unit 1 transaction, plus timer.device SendIO/WaitIO).
Use five repetitions per fixture, the same observer object in both arms,
and the 768 MiB configuration. Return 77 from failed clipboard OpenDevice
means BLOCKED transaction, never PASS. No unit 0 clipboard access. Compare
actual output bytes and child lifetime, not solely return codes. Record
actual arenas through the internal-API controller. These fixtures do not
retroactively qualify v2 or change timing thresholds.

## Amendment 5 — 2026-12-31, host-test retry only

The full `make -k test` completed with 39 failed targets: 34 sanitizer runs
reported LeakSanitizer's ptrace limitation, and five recipes used relative
`regressions/` paths in an out-of-tree invocation. Run the four built core
executables explicitly (make skipped their final recipes after failed
prerequisites). Retry only the 39 failed targets outside the tracing sandbox,
with a `regressions` symlink in the owned output directory and unchanged test
sources/options. Preserve the failed run and separate configurations. Do not
disable leak checks or claim the initial full invocation passed.

## Amendment 6 — 2026-12-31, public child-lifetime cross-check

The internal related-task fixture retains its caller reference while observing
the child. Add five public RunFile repetitions per arm, using the identical
original related guest, to test normal root release while the child remains
alive. Require return 42, library open count elevated after root return and
restored after child exit; retain native counters across these phases. Actual
arena addresses are unavailable through the public API, so this corroborates
API/lifetime behavior, not a separately observed placement class.

## Amendment 7 — 2026-12-31, within-context B02 reuse

Add an original guest performing 16 allocate/free cycles in one context,
checking successful allocation, exact pointer reuse and restoration of Fast
free bytes. Five repetitions per arm, RAM 768 MiB, identical controller v2;
select only `heap-reuse`, preserving earlier integration binaries/evidence.
The initial B02 phase program did one allocation per context and therefore
did not establish repeated reuse inside one guest lifetime.
