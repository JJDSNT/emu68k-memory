# A2 — native capability, placement and demand evidence

2026-12-31 UTC. Owner: Jaime Dias. Independent research, closed for review.
Overall placement qualification remains **INCONCLUSIVE**; no elastic memory
implementation was attempted. The primary finding is a bounded missing native
contract, not a successful sparse-memory result: ordinary accounted allocation
and full release work in the selected hosted system, but no supported combined
stable reservation/incremental backing/common-budget contract was established.
See [CAPABILITIES](CAPABILITIES.md) and [design comparison](DESIGN-COMPARISON.md).
Thirty paired timing boots produce 13 PASS and 2 INCONCLUSIVE pointwise
gates. Minimal Execute is slower in the point estimate: +15.98%,
95% interval [+8.92%, +22.99%], so its 10% noninferiority gate is unqualified.
This adverse result is retained alongside the functional high-placement passes.

## Frozen comparison and evidence chain

Work order: [A2](../../../docs/agent-execution-plan-a2.md). Research starting
revision 9e07557cc61132d8f1455d802b34540dfa8b0108; preregistration
327c4834a39832d05f5f670039bcb698d894445b; baseline-only timing amendment
cf97944 committed before any candidate timing. [PLAN](PLAN.md) and
[ENVIRONMENT](ENVIRONMENT.md) preserve both initial freeze and appended facts.

Module/source d96306948f915be86de7628784408d8e57e6074c, Moira
1efd69467ca13b27b2fb40febd5cb31dbecdea5f, qualified OS/SDK image
d02e9b6ff6995d89244e7621ce4c677b41a05307, GCC 10.5/binutils 2.32,
Linux x86_64 WSL2/i7-8550U, little endian. Native provision 805306368 bytes,
one VM at a time, interpreter0, no external chipset. Known graphics initialization
limitation leads to real AROS emergency-shell execution; graphics is unqualified.
The selected emulator is deliberately newer than the image; audited native
capability/timer/clipboard-service blobs match, while emulator device code
differs and comes from the frozen selected module/objects. This does not
qualify the whole mixed-revision OS.

The only emulator delta remains A1's MEMF_31BIT removal from the fixed32MiB
arena request. All other emulator objects and the observer object are identical
within each matched comparison. Each manifest records actual arena span,
source/engine/image/configuration and hashed input/module/stage/runner identity.
High placement is observed, not assumed from flags. A1's published subtree
tree 94e8e780fdee04133216d6df7e8a8ab43677e528 and its read-only checksums
are preserved. Neither A1's observations nor its overall verdict were relabeled.

## A2.1 — primary native capability result

Ordinary native allocation: 30 pilot and 180 repeat allocation/free cycles
(three sizes × two flags × 5/30 repetitions), plus5 pilot and30 repeat independent
two-block lifetimes. All initialization, marker, live-view and counter checks
passed. Repeat-cycle ANY/low drift is zero. Releasing one whole owned block
leaves the other intact. This is not selective backing release from a common
reserved view, nor reserved-address reuse after free.

Supported page-stat query returned FALSE with untouched sentinels: page-budget
counters are NA. Host page size4096 is a separate observation. Selected hosted
AllocPages wraps host mapping without establishing the common Exec budget and
independent reservation ownership needed here; MapGlobal's generic fallback
does not supply it. No uncharged mmap, forced fixed mapping, invalid/unmapped
access or general reservation subsystem was used. The progression stops before
reserve/back/reclaim/reestablish, with capability UNAVAILABLE in the audited
contract. Native x86_64/AArch64 MMU sources are inspected but not experimentally
qualified. Other-target runtime absence is BLOCKED, not proof of absence of
those architectures' capabilities.

[Capability matrix and exact source evidence](CAPABILITIES.md), [repeat log](raw/capability-repeat-guest.txt),
[latency/cycle table](capability.csv). Operation latency summaries are descriptive
within one boot; short free timings approach the clock quantum. Mapping,
reservation metadata, rollback/pressure and concurrency costs remain NA.

## A2.2 — bounded placement and calibrated timing

Five baseline-only independent pilot boots precede [frozen numerical gates](TIMING-PLAN.md).
Supported hostlib CLOCK_MONOTONIC reads use the explicit Linux x86_64 ABI.
Nominal 1 ns resolution differs from observed ~100ns positive increments;
calibration has zero backward reads. Grouped20,000 read overhead and coarse
200 Hz AROS EClock/GetUpTime are retained. The clock is a measurement facility,
not a qualification of host memory primitives.

The definitive comparison uses30 paired independent boots (AB/BA alternating),
three contexts per workload per boot, 270 contexts per arm/540 total. Each uses
the same three original workloads: minimal return, integer sum, and20,000
native IoErr calls. Setup/postprocessing, hunk loading, original Execute,
context create and teardown are separate. Execute includes original engine
setup; service timing includes interpreter/loop/native calls and is not a
pure per-transition latency measurement. The first cold create remains visible.
All 270 candidate arena spans are wholly above 4 GiB; all 270 baseline spans
are wholly below 2 GiB. All 540 context result/engine/lifetime checks passed.
All 540 definitive lifetimes also recover their exact pre-context native
ANY/31BIT counters. In contrast, each baseline pilot retains 144 bytes after
its first context, then has zero drift in the other eight. That first-use
delta is not fully attributed. The definitive stage adds the independent
clipboard/demand fixture files but uses the same timing binary; its matched
arms share one identical stage. Pilots determine method/margins, not the
definitive comparison's baseline observations.

Numerical disposition: 13 PASS, 2 INCONCLUSIVE, no FAIL under the frozen rule.
Minimal Execute ratio is 1.1598 [1.0892, 1.2299] against a 1.10 upper gate;
minimal loading is 1.1272 [0.9958, 1.3020] against 1.20. Neither establishes
noninferiority. CPU Execute is 0.9976 [0.9735, 1.0248]; service Execute is
0.9848 [0.9648, 1.0058], both PASS at 10%. These results do not erase the
minimal-execution slowdown, establish a universal speedup or justify an
unreviewed tradeoff. Its cause was not isolated in this campaign.

[All 15 pointwise gates, estimates and95% intervals](MEASUREMENTS.md),
[paired summary CSV](timing-summary.csv), [all 540 observations](timing-observations.csv).
The analysis uses prespecified per-boot medians, geometric paired effect and
10,000 paired bootstrap resamples; margins are 10% for setup/Execute and 20% for
create/load/teardown. No outlier removal or successful-run substitution occurs.
Loading remains only a few microseconds, so its uncertainty is not erased by
the nominal clock resolution. Serial boots share one host; frequency, scheduling
and possible temporal correlation limit inference. Pointwise intervals are
not simultaneous family-wide guarantees or qualification of real applications.

Real translated JIT execution, matching Kaffeine chipset integration, AArch64,
other native hosts and big-endian hosts remain BLOCKED by missing suitable
qualified runtimes. Existing JIT standalone gating was respected. Read-only
chipset/Rigel references were not treated as qualification of another revision;
no other-agent build or new infrastructure was used to manufacture coverage.
These blockers did not stop native capability, clipboard or demand research.

## A2.3 — clipboard and demand

Native clipboard unit1 passes5/5 per arm with all 40 bytes compared. Guest
DoIO and SendIO/WaitIO each fail5/5 per arm at READ(actual0, expected40),
after successful WRITE/UPDATE. Guest byte equality was not performed.
The selected DEV_STD bridge omits clipboard transaction-ID translation and
updated offset output; native UPDATE invalidates clipID, and the guest's reset
before READ never reaches the native twin. Source and differential operation
logs identify that protocol gap for this module, independent of high placement.
Native IOStdReq/IOClipReq both measure96bytes, so size alone is not the cause.

A2 original fixtures explicitly release ports/requests/devices on failures.
All 10 guest attempts per arm now have zero native delta after teardown;
A1's 208-byte loss/attempt and signal warnings remain preserved. No bridge fix
was applied. Native service's cold first transaction retains20,992bytes;
subsequent four retain zero. Its source of retention is not fully attributed.
[Integration diagnosis/provenance/lifetime](INTEGRATION.md), [raw operations](raw/clipboard-baseline-guest.txt),
[candidate operations](raw/clipboard-candidate-guest.txt).

Four original synthetic workload classes have measured payload high-water
4096,262144,4194304 and8388608bytes. Five repetitions per class/arm yield
20 passing contexts per arm: guest result42, counter agreement, sampled pattern
and pointer checks, free/alternate-reuse/all-free stages. No representative
real application was available. Utility I/O checks return counts and sampled
patterns but reuses its buffer; it does not independently prove full file
byte equality. A1's separate exact256byte file comparison remains available.

Guest free/largest/total and native initial/create-load/peak/final/release
timings are retained in [demand summary](demand-summary.csv) and
[all phase observations](demand-observations.csv). Guest payload frees recover
guest heap space but return zero native arena budget; teardown recovers the
context charge. Whole-run peaks include observer process/stack/runtime,
loader/I/O/metadata. Cold first-use drift is retained, not estimated away.
The A2 create-plus-load delta is 33,934,400 bytes in these demand runs; the
observed whole-run peak is 38,239,216 bytes (utility: 38,239,280), identical
between arms, and every post-teardown native delta is zero. These scopes
include costs beyond A1's create-only 33,931,264-byte observation. Native
charge returned between transformed and all-free phases is zero for all
classes. The unchanged guest total is 32,898,048 bytes; measured guest free
at payload peak ranges from 32,855,424 (utility) to 24,470,640 (fragment8m),
with largest block 16,711,672 in these classes. These are not model savings.
[Sampled RSS](resident-summary.csv) identifies whole-process VM child versus
bootstrap parent, not per-context physical demand or precise continuous peaks.

Existing synchronous DOS buffer views and device payload views are documented
with byte/typed representation, ownership, contiguous-span and async retention
contracts. No new sharing implementation, copy-count reduction or zero-copy
speedup was demonstrated. Chip RAM and DMA require separate stable-view tests.

## Failures, costs and interpretation limits

All attempts are visible in [raw schema/index](raw/README.md). Clipboard
baseline capture015 returns transport1 because the initial runner accepted
only bootstrap1 but observed0; scientific operation logs are complete. The
original misclassification remains. Candidate demand020 completes all probes
then fails normal unmount; exit1, missing lifecycle and OS statusNA are kept
with a recovery note. No replacement run was substituted. Normal-unmount
retries and0/1transport handling were corrected before definitive timing, whose
manifests all use the same runner. These are harness limitations, not hidden
candidate passes or evidence of a placement defect.

Ordinary native ANY and31BIT pools overlap and cannot be added. Native budget,
guest free space, virtual reservation, physical backing and RSS are distinct.
Moving32MiB above4GiB reduces low-pool pressure when that placement is actually
obtained, not total native consumption. No elasticity, growth past32MiB,
4GiBusable guest RAM, accounted sparse mapping, selective arena reclamation,
pressure/concurrent-mapping qualification, universal bindings, graphics,
successful guest clipboard, JIT, chipset or cross-architecture portability
has been demonstrated. A passing microfixture is not a production release gate.
Host MemAvailable is recorded at discovery and closure, not continuously;
there was no deliberate memory-pressure experiment. Disk gates ran before
builds/boots, and the actual bounded native requests stayed far below half
the observed native free pool. The interim unmount error briefly left an
unreadable owned overlay work directory; its cleanup and warning are retained.
Closure [027](raw/027-closeout.json) confirms unchanged source/A1 checksums,
no owned live AROS guest and 385,101,869 workspace bytes within the 2 GiB budget.
The central registry marks this owned A2 workspace closed; qualified inputs
remain read-only.

## Hypotheses and stop decision

| Hypothesis | A2 disposition | Evidence and limit |
| --- | --- | --- |
| H1 — unused fixed capacity | Supported for original synthetic classes; real applications INCONCLUSIVE | Payload HWM4KiB–8MiB with unchanged32MiB arena; guest free and native charge reported separately; per-context residency unknown |
| H2 — stable address space with dynamic backing and low cost | NOT RUN for elasticity | Required combined native primitive contract unavailable in selected path; placement timing does not test changing backing |
| H3 — native budget governs scalable capacity | Ordinary accounting PASS; elastic capacity NOT RUN | Aligned native allocations charged/recovered, fixed guest cap unchanged; no uncharged-page substitution |
| H4 — improved sharing reduces movement | NOT RUN for improvement; existing paths documented | Native byte buffers/retention obligations identified, guest clipboard fails; no measured copy reduction |
| H5 — independent native placement | Supported for passing tested interpreter contracts; overall P1 INCONCLUSIVE | Actual span observations and paired timing gates are scoped; common clipboard failure and remaining targets/integration prevent universal qualification |

The conditional models compare fixed, smaller/adaptive, sparse contiguous and
segmented/hybrid alternatives without selecting elegance or treating low-pool
relief as savings. [DESIGN-COMPARISON](DESIGN-COMPARISON.md) supplies measured
inputs, explicit unknown overhead and falsifiers. Sparse elasticity first needs
an owned, budgeted reserve/back/reclaim contract and qualified runtime. A
smaller fixed-size comparison needs explicit agreement on capacity/compatibility
changes. A segmented alternative needs a separately authorized contiguous-span,
retained-pointer and translation-cost experiment. None is implemented here.

**Stop for independent owner review of A2 before R2.** R2 is the broader
comparison/prototype stage in the research roadmap, not another name for A2.
No allocator, paging subsystem, budget redesign, upstream change or PR is
authorized by these results. AROS/m68kemu/m68kjit/Moira/Rigel remain upstream
work attributed to their documented authors; this campaign contributes original
research fixtures, measurements and analysis.
As documented in the [project attribution](../../../README.md), Fabian
Schmieder introduced the original m68kemu arena and Michele Dipace (kaffeine)
subsequently expanded compatibility and developed the optional JIT. A2 does
not claim authorship of those designs or alter their architectural ownership.

Artifacts: [REPRODUCE](REPRODUCE.md), [verdicts](verdicts.csv),
[raw/schema](raw/README.md), [original scripts](scripts/), [deltas](patches/README.md),
[publication and remote readback](PUBLICATION.md), CHECKSUMS.sha256.
