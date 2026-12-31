# A1 — fixed-arena baseline and native placement

2026-12-31. Research deliverable closed for independent review. **Partial
functional qualification; P1 overall INCONCLUSIVE.** Genuine hosted AROS
evidence supports the fixed native cost and tested placement independence.
Clipboard failed in both arms; performance, JIT and other configurations remain
unqualified. No elastic-memory implementation is authorized by these results.

Module: AROS `d96306948f915be86de7628784408d8e57e6074c`; OS image/SDK:
`d02e9b6ff6995d89244e7621ce4c677b41a05307`; Moira:
`1efd69467ca13b27b2fb40febd5cb31dbecdea5f`. Intel x86_64 Linux/WSL2,
little endian, interpreter, no external chipset. The selected source built
without fallback. [Environment](ENVIRONMENT.md), [preregistration/amendments](PLAN.md),
[reproduction](REPRODUCE.md), [verdicts](verdicts.csv),
[derived runs](raw/runs.csv), [summary](raw/summary.json).

## Observed baseline and costs

The 512 MiB pilot ran genuine original 68k guests. Five public RunFile calls
returned 42. The internal observer then ran 30 allocation/touch/free contexts
(six size/type conditions, five each) and 40 minimal executions across 1/2/5
simultaneously live independent contexts. Ten contexts were skipped in all five
512 MiB scaling repetitions because they exceeded the preregistered half-free
native budget. [Pilot log](raw/probe-v2-baseline-guest.txt).

The matched configuration used 805,306,368 native bytes: 536,870,912 low and
268,435,456 additional RAM through the existing bootstrap. It admitted all
1/2/5/10 scaling conditions within the same safety bound. Each arm created
120 measured contexts in the phase/scaling experiment: 90 minimal executions
and 30 allocation/touch/free guests. Context structure and arena addresses
were distinct while simultaneously live; guest tasks are not counted as
independent contexts. Each configured condition has five repetitions in one
boot, not 30 independent paired boots. [Baseline raw](raw/probe-v2-baseline-768-guest.txt),
[candidate raw](raw/probe-v2-candidate-768-guest.txt).

| Quantity, bytes | Baseline | Unconstrained policy | Interpretation |
| --- | --- | --- | --- |
| Requested arena per context | 33,554,432 | 33,554,432 | Fixed capacity unchanged. |
| Compiled sizeof context structure | 375,376 | 375,376 | Excludes separately owned objects/allocator costs. |
| Repeated native ANY free-counter reduction at create | 33,931,264 | 33,931,264 | Arena plus context/initialization/accounting effects. First observation per process was 33,931,408; retain the additional 144. |
| Native 31BIT reduction for a low arena in 768 MiB configuration | 33,554,432 | 33,554,432 on low fallback | Metadata is served from the higher native pool here. |
| Native 31BIT reduction for a high arena | Not observed | 0 at create | Moves pressure off the low pool; total native cost persists. |
| Initial guest ANY free / largest / nominal total | 32,885,760 / 16,711,672 / 32,898,048 | Same | Nominal total exceeds free by 12,288 even before execution; source's reserved-hole accounting explains this distinction. |
| Guest ANY free after the minimal guest | 32,860,640 | Same | Large unused logical heap in this synthetic workload; not a residency measurement. |
| Warm public B05 native bytes held after root return | 38,205,424 | 38,205,424 | Arena plus live child/runtime resources; recovered after child exit, not a pure arena/engine cost. |

The repeated create charge exceeds the arena plus compiled context size by
1,456 bytes. This is an observed aggregate difference; semaphore initialization,
allocator bookkeeping and rounding were not independently attributed. The first
144-byte difference and public API's first 128/144-byte retained differences
were not silently discarded or labelled production leaks. Warm idle controls
had stable native counters. Native ANY includes 31BIT: these columns are never
summed. [Run schema and derivations](raw/README.md).

Allocation requests were 4,096, 262,144 and 1,048,576 Chip bytes, and 4,096,
262,144 and 4,194,304 Fast bytes. The guest first allocated without payload
touches, then wrote and verified a marker on every 4,096-byte interval and the
last byte. This is page-stride touching, not a claim of a full payload sweep.
All 120 phase checks per arm agreed with the existing guest free/largest/total
queries and pointer round trips. In all 30 contexts per matched arm, touch
changed the native free counter by zero; guest free restored guest counters
exactly and released zero native bytes at that phase. Allocation added 128
native bytes of retained bookkeeping in these fixtures. Teardown restored the
pre-create native ANY value for every B02 context. The arena remains allocated
between guest free and context teardown.

An additional guest ran 16 allocate/free cycles in a single context, checking
successful allocation, exact pointer reuse and restoration of Fast free bytes:
five repetitions per arm. [Reuse baseline](raw/reuse-baseline-768-guest.txt),
[reuse candidate](raw/reuse-candidate-768-guest.txt). No exhaustion test or maximum
usable guest allocation was performed; the largest successful payload here is
4,194,304 bytes, not a capacity limit.

## Placement and observable behavior

P1 changes one arena AllocMem flag. The [exact patch](patches/p1-native-placement.patch)
keeps native accounting, size, zeroing, layout and guest allocator unchanged.
All other emulator objects and each comparison's observer object were reused.
There is no additional bridge payload-copy path in this delta; runtime copy
counts and underlying service copies were not instrumented.

In the phase/scaling candidate, **105 arenas were entirely above 4 GiB and 15
entirely below 2 GiB**. The low arenas are three allocator fallbacks in each
10-context repetition; they are not high-placement successes. The matched
baseline's 120 arenas were entirely below 2 GiB. Native base/end observations
are per lifetime in the CSV and original logs. Integration added 25 high
candidate arenas (20 passing contexts and five failed clipboard contexts),
and reuse added five passing high candidate arenas. Corresponding baseline
arenas were low. No 2–4 GiB or straddling arena was observed/qualified.

| Contract | Measured outcome, each arm | Qualification limit |
| --- | --- | --- |
| Public RunFile startup/return | 5/5 return 42 in matched 768 MiB configuration; initial baseline also 5/5 | Public API exposes no actual arena address. [Baseline](raw/smoke-baseline-768-guest.txt), [candidate](raw/smoke-candidate-768-guest.txt). |
| Independent contexts, heap phases, Chip/Fast queries | 120/120 phase/scaling contexts pass per arm | Private setup entry; finite synthetic programs, five samples per condition. |
| Within-context repeated reuse | 5/5 contexts, 16 cycles each | One 4,096-byte Fast request pattern. |
| Related guest task sharing | 5/5 observe shared 0x11223344; reference count 2 after guest parent return, 1 after child completion | One original CreateProc scenario. Internal observer retains its caller reference until child completion. |
| Public root release with live child | 5/5 return 42, open count 1 → 2 after root → 1 after child; native memory held then recovered | Genuine RunFile normal release corroborates lifecycle. Public arena address unavailable. [Baseline](raw/public-related-baseline-768-guest.txt), [candidate](raw/public-related-candidate-768-guest.txt). |
| Relocatable guest loading and stack/CPU | Phase guests use HUNK_RELOC32; CPU/stack fixture 5/5 returns 2,147,450,880 | Selected integer/stack cases, not general ISA/loader compatibility. |
| Native DOS buffer and handle path | 5/5 exact 256-byte output equality, including NUL/high-bit bytes | Write/close and native verification read; no claim about every API/shadow/handle. |
| Supported async completion | timer.device SendIO/WaitIO 5/5 | Request completion/lifetime, not asynchronous payload-buffer sharing. |
| Clipboard unit 1 transaction | **FAIL 5/5**, return 20, both arms; five unfreed-signal warnings per arm | No successful clipboard data comparison. Origin remains undetermined; failure branch omits explicit cleanup. |

Integration evidence: [baseline](raw/contracts-baseline-768-guest.txt) and
[candidate](raw/contracts-candidate-768-guest.txt). CPU results, shared data and
file output bytes match. No new functional failure was observed in the tested
candidate contracts. The clipboard failure is present in both experimental
arms, not established as an upstream defect. Source inspection finds a generic
IOStdReq bridge and a clipboard request-size requirement worth investigating;
the failing operation and cause were not isolated. Its 208-byte per-attempt
native counter loss and signal warnings remain negative evidence. The controller's
`bytes_ok=1` for failed clipboard is an unperformed-check default, **not verified
clipboard bytes**. No repair was folded into this campaign.

## Timing, residence and limitations

ReadEClock reports 200 Hz: one tick is 5,000,000 ns. Create/release and combined
setup+execution ticks are retained; a zero-tick result is not zero physical
duration. The B02 observer adds waits, its own native process/runtime and I/O;
those costs are outside a production guest and are identical across arms.
Public RunFile timing combines setup/loading/execution/teardown. Native transition
latency and pure guest execution were not separately timed. Host-suite activity
overlapped exploratory pilots. Consequently no numerical noninferiority margin
or confidence interval was fitted after seeing candidate timings, no definitive
performance gate passed, and no 30-pair benchmark is claimed.

External VmRSS samples cover each process named AROSBootstrap inside the run's
PID namespace. The bootstrap parent and AROS child share that name; the collector
did not record their PIDs. Values are individual-process RSS, never their sum,
and cannot be assigned to a context or exactly aligned to a guest phase.
The maximum observed per-process RSS in scaling runs was 371,507,200 baseline
and 371,396,608 candidate bytes. These maxima from single runs are not a
statistical savings result. Internal fixtures also load both controller-linked
emulator code and the real module. Per-context residency/commitment, native
engine/chipset peak costs and production application footprints remain unavailable.

The display driver failed in every boot, leading to the emergency shell.
Exec/DOS/timer guest execution remains genuine AROS runtime evidence; graphical
integration is blocked. Hosted status 1 is normal Shutdown, confirmed from
identical bootstrap source at both revisions. Successful guest verdicts and
failed clipboard verdicts are read independently from that process status.

The initial host `make -k test` exited 2: 34 LeakSanitizer/ptrace failures and
five relative-path recipe failures in the out-of-tree harness. All 39 retried
targets passed outside the tracing sandbox with unchanged sources/leak checks
and a path symlink. All four separately executed core binaries passed. This is
split host-side evidence, not a single full-suite pass or AROS runtime result.
[Initial suite](raw/016-host-tests.json), [core](raw/030-host-core.json),
[targeted retry](raw/031-host-retry-untraced.json).

A1.3 completed a [source capability inventory](SOURCE-AUDIT.md). Actual JIT
execution is gated to standalone flavour in the pinned source; no suitable
qualified standalone runtime was used. Kaffeine chipset and AArch64 hosted/native
runs remain NOT RUN/BLOCKED. Native reserve/map/reclaim/accounting APIs were not
runtime-qualified. No host mmap analogue substitutes for those contracts.

## Review boundary and falsification

Not demonstrated: real-application demand distributions; dynamic backing or
capacity beyond the fixed arena; 4 GiB guest compatibility; reduced native
total cost; portable reserve/commit/reclaim; universal native placement;
all supported bindings/async buffer lifetimes; successful clipboard, graphics,
JIT/chipset or big-endian host execution; performance noninferiority.

The placement interpretation would be falsified for a claimed contract by a
reproducible high-only output/lifetime/accounting failure on the matched setup,
a demonstrated hidden low-address dependency, or evidence that the observed
arenas were not charged through the native allocator. The H1 interpretation
would not generalize if representative applications substantially consume the
arena or fixed overhead outweighs recoverable capacity. Current microfixtures
cannot settle either broader question.

Additional bounded experiments are justified after review: isolate the clipboard
failure/fixture cleanup, qualify a suitable standalone JIT target, improve timing
and per-process attribution, and select representative licensed workloads.
The partial P1 gate does not select an elastic-memory design. **Stop here for
owner and independent review before R2 or another implementation campaign.**

Artifacts: [PLAN](PLAN.md), [ENVIRONMENT](ENVIRONMENT.md),
[REPRODUCE](REPRODUCE.md), [SOURCE-AUDIT](SOURCE-AUDIT.md),
[raw evidence/schema](raw/README.md), [scripts](scripts/), [patch](patches/README.md),
[verdicts](verdicts.csv). Research checkpoints: `e245aeb` (preregistration),
`f640ba4` (source/build), `c103297` (initial observer failure), `b35806a`
(corrected fixture/high-memory freeze), `c66ad93` (placement/integration data).
The closure/publication descendants include this report and final derived tables;
see repository history and [publication record](PUBLICATION.md). No upstream
repository, PR or qualified image was modified.

## Independent review summary

| Hypothesis | Status | Evidence and limits | Next decision |
| --- | --- | --- | --- |
| H1 — unused fixed capacity | Supported for tested microfixtures | Fixed 33,554,432-byte arena and repeated 33,931,264 native create charge; minimal guest leaves 32,860,640 guest heap bytes free. Residency and real-application generalization unproved. | Review workload relevance and attribution before choosing an alternative. |
| H2 — elasticity without material execution cost | Not tested by P1 | Fixed backing throughout; no definitive performance gate. | Requires a separately agreed campaign and numerical gates. |
| H3 — capacity governed by native budget | Not tested by P1 | Native allocation stays accounted, but guest capacity remains fixed. | Review native capability qualification and compatible guest ranges. |
| H4 — improved sharing | Existing bridge fixtures only | Shared parent/child allocation, exact DOS bytes and timer completion; no measured copy reduction, clipboard failed. | Review actual copy sites and unresolved device lifetime coverage. |
| H5 — independent native placement | Supported for the passing tested interpreter contracts; overall P1 INCONCLUSIVE | Actual whole high spans, matching selected outputs/accounting/lifetime. Low fallbacks separated; clipboard fails both arms; 2–4 GiB/straddling, full integration and performance unqualified. | Independent review of raw identities, one-line delta and remaining contracts; no universal compatibility claim. |
