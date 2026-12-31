# Independent review of A1 and agent work order — A2

Date: 2026-12-31. Owner: Jaime Dias. Status: original authorized work order; A2 hosted partial results have since been published. Read [AGENTS.md](../AGENTS.md) and the central SDK rules before working.

**Current priority amendment:** read [A2 — native AROS as architectural reference](a2-native-reference-amendment.md) before resuming. Its target priorities supersede the earlier optional-coverage language; do not retroactively change the frozen hosted experiment.

## Independent review of A1

Reference: [A1 results](../results/A1/2026-12-31-linux-x86_64-d96306948f/RESULTS.md), [source audit](../results/A1/2026-12-31-linux-x86_64-d96306948f/SOURCE-AUDIT.md), [original placement delta](../results/A1/2026-12-31-linux-x86_64-d96306948f/patches/p1-native-placement.patch), [raw evidence](../results/A1/2026-12-31-linux-x86_64-d96306948f/raw/README.md).

The review checked the published patch and independently recounted actual arena placements from baseline/candidate guest logs. The source delta removes only MEMF_31BIT from the arena request; it neither changes its size nor implements backing elasticity. The phase/scaling logs contain 120 passing lifetimes per arm: baseline 120 below 2 GiB, candidate 105 above 4 GiB and 15 below 2 GiB. The integration logs contain 25 lifetimes per arm, with 20 passing and five clipboard failures in each; candidate integration arenas are all above 4 GiB. The high-address observations are genuine bounded interpreter evidence on x86_64 Unix-hosted AROS. Review did not reexecute workloads or independently qualify the whole OS/SDK combination.

A1 measured a repeated native create charge of 33,931,264 bytes (32.36 MiB), a 33,554,432-byte fixed arena, 32,860,640 guest ANY free bytes after minimal guest execution, and zero native bytes returned at guest free in the tested phase workloads. This confirms a fixed native allocator charge and unused guest logical capacity in these fixtures. It is not a per-context physical-residency or representative application demand measurement. Moving the arena relieves the low-address pool when high native placement is available; total native charge is unchanged.

Disposition:
- H1: supported for the tested workloads; representative application demand remains unmeasured.
- H5: experimentally supported for the tested high-placement interpreter contracts, not universal qualification.
- H2/H3: not tested by the placement delta.
- H4: existing file-buffer semantics exercised; no new sharing improvement demonstrated.
- P1 overall: retain A1's INCONCLUSIVE verdict (unqualified performance, clipboard, graphics, JIT, chipset and other hosts). This is not a rejection of H5. Do not relabel previous results or count low fallbacks as high successes.

The owner authorizes A2 research below, not broad implementation or upstream changes. The objective is to discover whether stable guest virtual addresses and incrementally accounted backing can coexist with efficient native access. The clipboard is a separate work item; a failure common to both arms must be investigated and preserved, but must not block independent memory-capability experiments.

## A2.0 — prepare and preregister

Use a new campaign directory under `results/A2/<UTC-date>-<target>-<short-revision>/`. Retain A1 intact. Read its environment, reconstruction instructions and raw schema, the [original A1 work order](agent-execution-plan.md), [hypotheses](research-hypotheses.md), [host capability inventory](host-memory-capabilities.md) and [evaluation criteria](evaluation-criteria.md). Keep the A1 artifact and evidence contract; use a separate plan per materially different target/design.

Inventory central qualified SDK/image pairs and available runtimes, including standalone x86_64 and AArch64 as feasible. Existing local `aros-jst-chipset`, Rigel and other projects may be consulted read-only for relevant integration fixtures and prior documentation; do not modify them or presume those environments qualify the selected source. Follow central workspace registration/locking/storage rules. Avoid rebuilding a full toolchain or installing new infrastructure merely to complete optional coverage; report missing prerequisites. Exact source/image/SDK/engine revisions, compatibility assumptions and all experimental deltas must be recorded. Prefer the original A1 module revision and compatible qualified runtime for comparison; distinguish any alternative revision.

Commit PLAN.md and ENVIRONMENT.md before qualification. Record each independent work item's baseline, target, expected behavior, acceptance gates, exclusions, memory/time budget and stopping condition. Use modest bounded allocations in isolated research runs, native-supported accounting, and normal cleanup. Do not turn an unavailable capability into a claimed success by substituting Linux-only behavior.

## A2.1 — establish the host memory contract (primary work item)

Start this independently of the clipboard, JIT or graphical blockers. The current source inventory found that hosted KrnAllocPages maps anonymous host pages, but does not establish ordinary native Exec MemHeader budget accounting or an independent reservation contract. Native targets expose different MMU mechanisms. The research must distinguish virtual address reservation, native budget commitment, physical backing, host RSS and guest-visible capacity.

Build a capability matrix per available target, with exact source citations and, wherever supported, a small standalone native AROS probe. First establish the documented API and supported allocation/ownership model; do not misuse unrelated kernel interfaces or map pages that are not owned by the probe. Do not bypass native accounting or change system-wide memory policy. For unavailable capabilities, report BLOCKED or UNAVAILABLE, with evidence. A host-only analog can be supplementary and cannot qualify AROS.

Questions to settle:
1. Can a native virtual range be reserved at a stable address without charging its full nominal size as ordinary backing?
2. Can independently accounted backing be supplied incrementally to that range while preserving existing byte addresses and contiguity of the native view?
3. Can selected backing be released and the budget restored without invalidating remaining live native views?
4. Is the same virtual address usable again through a supported, correctly owned mapping operation, with well-defined initialization semantics?
5. What are granularity, alignment, metadata costs, time costs, failure behavior, synchronization and target limitations?
6. Are the memory required by the mapping itself and any allocation charged to a common, enforceable native resource budget? If not, identify the missing primitive/accounting obligation instead of presenting uncharged allocations as savings.

Probe progression, where supported: baseline native allocation/free; reserve-only; incrementally back two or more small, modest spans; verify unique markers and stable offsets; verify a contiguous view over backed adjacent pages; release one unused span while confirming the remaining live span; reestablish backing and verify the documented initialization behavior; tear down and reconcile counters. Use only owned, valid memory with support established by the native APIs; do not deliberately access unmapped/protected ranges or leave live native references to released backing. If any operation lacks a supported contract, stop that probe and document the gap.

Measure native general/low pool counters (overlapping subsets), any distinct page allocator counters, virtual range bytes, committed/backed bytes, actual known resident scope where observable, page size, metadata and operation latency. Use a small pilot and repeat cycles enough to detect accounting drift, retaining raw runs. A successful reserve call alone is not a pass for elasticity. Record actual capabilities independently and the source of every counter. Do not redesign Exec/MMU or implement a generic reservation subsystem in this work order.

Deliver a matrix for hosted x86_64, hosted AArch64, native x86_64, native AArch64, with columns for stable reservation, incremental accounted backing, contiguous native views, reclamation, lifecycle/accounting and qualification status. Unavailable runtimes are explicit, not inferred from another target.

## A2.2 — close the placement evidence gaps (independent secondary work item)

- Improve the A1 comparison methodology: choose a documented suitable monotonic timer, calibrate its granularity/overhead, separate setup/loading, guest execution, native service transition and teardown where feasible. Group operations when needed to exceed timer granularity without silently changing their semantics. Use paired independent boots or explicitly justify another independence unit; freeze noninferiority thresholds and method after the baseline pilot and before candidate timing comparisons. Record effect sizes, uncertainty, sample counts and all failures. Aim for sufficient repeated measurements (A1 suggested 30 paired observations), not a performance claim from a coarse tick. If the clock cannot support the comparison, report it as unqualified.
- Qualify actual high placement under a suitable standalone JIT environment if already available. Confirm translated execution is genuinely active (not a mock engine or interpreter fallback), and preserve the one-variable A1 placement comparison. Do not override engine platform gating to manufacture a result. Record engine version, actual native span per lifetime, result data, native accounting, and cache/engine overhead. If no suitable environment can be used, keep this work item BLOCKED; proceed with A2.1.
- Check Kaffeine's actual chipset integration separately when a matching qualified environment exists. Read-only `aros-jst-chipset` and Rigel references may help select original/licensed workload fixtures. Verify chipset state and stable Chip RAM view; do not alter chipset or DMA semantics, its memory capacity, or other repositories.
- Repeat selected tests on AArch64 and other available relevant hosts (including big-endian only if available) without claiming portability from the x86_64 results. Use paired source/configurations and actual high-placement evidence, not just an unconstrained allocation request.
- Keep any observed baseline failure separate from candidate-specific failure. No production patch or upstream PR follows automatically from a passing research test.

## A2.3 — integration and demand evidence (independent secondary work item)

- Isolate the clipboard failure from A1 where feasible. Start with a minimal documented native service transaction to establish whether the service is actually available in the selected environment; then a comparable guest transaction. Record the failing operation/status, actual data comparison when performed, ownership, cleanup and resulting native accounting. Verify cleanup in fixtures; a failed operation is not evidence of a bridge defect until its cause is established. Retain the original A1 failure; if a fixture correction proves necessary, identify and retest both arms under the corrected fixture. Do not silently repair m68kemu or another repository in this campaign.
- Select a small representative set of original or appropriately licensed guest workloads, ranging from light native-style utilities to memory-demanding operations; record workload provenance, license, runtime prerequisites and actual measurements. Measure guest high-water requested bytes and guest free/largest/total, native initial/peak/final charge and release timing. If real applications are unavailable, use original workload classes but label their limited representativeness.
- Document direct native I/O buffer views already present, and identify a small number of high-value integration contracts for future sharing studies: contiguous span, bytes vs typed data, lifetime, async retention, ownership and endianness. No new sharing implementation is in scope.

## A2.4 — architectural comparison and stop gate

Use the evidence to compare the original arena, smaller configurable/adaptive arena, stable sparse contiguous native view, and segmented/hybrid backing. For each, distinguish source-derived feasibility, measured primitive costs, proven behavior and remaining assumptions. In particular:
- preserve the guest address map, reserved regions/handle namespace and live addresses;
- do not assume 4 GiB usable guest RAM;
- preserve native budget charging at successful guest allocation, without uncontrolled overcommit;
- evaluate whether the stable sparse view could preserve base-plus-offset access and current native buffers; if the required native mapping/accounting primitives are absent, say so;
- assess a segmented/hybrid provider as a potential fallback, including cross-segment native span handling, JIT/metadata costs, immutable live pointer/lifetime constraints and need for copies; don't claim zero-copy or negligible translation costs without measuring them;
- consider keeping Chip RAM separate from elastic Fast RAM;
- distinguish savings from freeing/reusing guest allocations, native-accounted backing recovery and actual residency.

Quantify potential benefit using measured A1/A2 data only and clearly labelled conditional models, including overhead and best/worst workload classes. Do not fabricate a benchmark or count moving memory above 4 GiB as a decrease in total consumption. Do not select an implementation solely because it seems elegant. State which next experiment would falsify the leading candidate.

Stop after publishing A2 evidence and a bounded recommendation for the next campaign, including its precise prerequisites. The owner has authorized research and modest standalone capability probes, not a new guest allocator, paging subsystem, resource accounting redesign or production implementation. Do not start R2 until the owner independently reviews A2. If a primary experiment is unavailable, explain the smallest missing capability and a feasible research alternative. Partial completion with transparent blockers is valid; do not stop all independent tasks merely because clipboard or JIT is blocked.

## Evidence and publication

Follow the A1 artifact contract: PLAN.md, ENVIRONMENT.md, REPRODUCE.md, RESULTS.md, raw/, scripts/, patches/ where applicable, verdicts.csv; add CAPABILITIES.md for A2.1 and DESIGN-COMPARISON.md for A2.4. Maintain per-run IDs/units/source/configuration, explicit NA for missing observations, original logs, reproduction commands, reviewer-readable raw links and actual sample sizes. Preserve preregistration and amendments; never overwrite A1 or earlier campaigns. Include calibration, source evidence and probe cleanup/accounting outcomes, not just success output.

Use PASS/FAIL/INCONCLUSIVE/BLOCKED/NOT RUN per target and contract, and explicitly distinguish UNAVAILABLE capability (supported conclusion with evidence) from an unavailable environment (BLOCKED). Finish with a hypothesis table H1–H5, quantified evidence and limitations, recommended next decision, and a summary of what has not been demonstrated. List commits and reproduction prerequisites. Update [results index](../results/README.md) incrementally and at closure. Publish only this repository's research files via the authorized workflow, verify remote readback, and stop for independent review. Do not change upstream repositories or PRs.
