# Raw A2 evidence and schema

All observed runs are retained. Command JSON `a2-command-v1` records UTC start,
exact argv/cwd, timeout, exit code, elapsed_ns, stdout/stderr and literal home
prefix redaction. It refuses overwrite. Failed attempts remain evidence.
`raw/001-inventory.json` pins source/SDK/image/input hashes and host inventory;
021/022 contain numbered source excerpts and attribution, not runtime results.

| Captures | Purpose | Primary logs |
| --- | --- | --- |
| 002–003 | Capability compile and ULONG calibration sentinel correction | Compiler commands/hashes/warning retained |
| 004–005 | Native allocation pilot5/repeat30 per condition | [Pilot](capability-pilot-guest.txt), [repeat](capability-repeat-guest.txt) |
| 006–007 | Original timing hunks and matched observer build | Binary hashes, same observer object |
| 008–012 | Five baseline-only independent clock/timing pilot boots | timing-pilot-0 through timing-pilot-4 files |
| 013–014 | Original clipboard fixture and observer build | Guest cleanup on every path |
| 015–016 | Native-first then sync/async guest clipboard, five per condition | [Baseline](clipboard-baseline-guest.txt), [candidate](clipboard-candidate-guest.txt) |
| 017–018 | Original demand fixtures and observer build | Payload classes/HWM/index offsets/hashes |
| 019–020 | Four demand classes, five repetitions per arm | [Baseline](demand-baseline-guest.txt), [candidate](demand-candidate-guest.txt), [recovery note](demand-candidate-recovery.json) |
| timing-pair-00…29-{baseline,candidate}.json | Frozen definitive timing series, AB/BA boot order | Corresponding -guest/-boot/-manifest/-resident/-lifecycle files |
| 023–024 | Retained-data analysis and 51 scoped verdict rows | Derived CSV/JSON/MEASUREMENTS; no guest execution |
| 025 | Artifact/configuration validation | Read-only A1 checksums/tree, paired configurations and retained failures |
| 026–027 | Close owned registry row and inventory closure | No owned live guest; source/A1 unchanged; storage/memory scope |

Each runtime manifest (`a2-runtime-v1`) gives UTC, run ID, arm, command, full
module/image revisions, kernel/bootstrap/module/runner hashes, every staged
input hash, immutable content-identified stage and 805306368-byte provision.
All definitive timing boots must share identical stage/runner/configuration
apart from the arm/module. Logs identify Moira engine0, actual full arena spans
and guest result. `--no-rss` produces an empty array, not a zero-byte RSS claim.

Guest lines are prefix + whitespace-separated key=value fields. NATIVE rows
record ordinary AllocMem ownership, phase/span/requested bytes, overlapping
native ANY/free and31BIT low_free, elapsed_ns and host monotonic t_ns. CHECK
records actual initialization/markers/accounting and drift. PAGE_STATS failed
queries are explicit NA. Virtual reservation/incremental backing were not run.
CALIBRATION includes nominal resolution, min positive step, zero/backward reads,
grouped overhead and clock errors; CALIBRATION_AROS separately exposes coarse
GetUpTime. CLOCK_MONOTONIC timestamps are host-clock values, not UTC.

TIMING records workload, rep0–2, actual arena base/end, arena bytes, five native
phase durations in ns, native pre/post counters, guest free/largest/total,
result/expected/engine/alive/verdict. Independence unit is a paired boot,
not each of its nine within-boot contexts. Actual placement is counted by
whole span, not assumed from unconstrained flags. The analysis retains all rows.

DEMAND records arm via manifest, class/rep, phase, arena span, guest heap
free/largest/total, successful live/HWM payload bytes, native ANY/low, durations
and monotonic timestamps. DEMAND_CHECK verifies counters and sampled payload
markers; DEMAND_RESULT/FINAL record return, engine and post-teardown native
delta. Peaks include observer/process/runtime, not just payload. HWM excludes
unmeasured application classes and is not per-context physical residency.
CLIP_NATIVE/CLIP_GUEST_OP expose actual operation/status/error/count/offset/ID;
DATA explicitly distinguishes performed equality from no comparison.

Resident arrays sample each identified AROSBootstrap PID, PPID, process role
(VM child or bootstrap parent), host t_ns and one-process resident_bytes at
roughly 50 ms. They must not be summed with Exec accounting or interpreted as
per-context exact residency. Lifecycle logs preserve bootstrap code and normal
unmount retry statuses and list only byte-identical input copyups pruned to
respect the workspace budget. Logs/config/results remain retained.

## Deviations and negative attempts

015 completed all probes but returned transport1 because the initial runner
accepted only bootstrap1; this boot exited0. The original lifecycle keeps that
misclassification. Later runner accepts0/1 with marker and always separates
scientific verdicts. No success log was substituted and guest clipboard is FAIL.
The selected bootstrap returns the child's WEXITSTATUS (021 source record);
its exit code alone does not classify a scientific contract.

020 completed all20 guest contexts with final A2_DEMAND PASS, then normal
unmount reported target busy. Command exit1, missing lifecycle and OS exit NA
are retained. Guest/resident/boot/manifest survived. Namespace termination
contains that run; the recovery note records chmod of its owned overlay work
directory and pruning only unchanged hashed input copies. No replacement run
or synthesized successful lifecycle exists. Later runner performs up to 20
normal-unmount attempts with 100 ms spacing. This change happened before the
definitive timing series; its exact hash is in every series manifest.

004/005 calibration and later timing pilots demonstrate nominal 1 ns versus
~100ns effective increments and coarse 200 Hz AROS ticks. A2 does not overwrite
A1's coarser timing or relabel its findings. Clipboard failure persists in
both arms despite fixture cleanup; mapping/JIT/chipset/other-target blockers
remain visible in their specific verdicts.
