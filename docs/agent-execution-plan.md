# Agent handoff — campaign A1: baseline and native address placement

Issued 2026-12-31. Owner: Jaime Dias. Status: ready for execution; no runtime results claimed.
This is a bounded research assignment, not a request to implement a new guest memory manager. Read [AGENTS.md](../AGENTS.md) first.

## Assignment to the executing agent

Establish a reproducible runtime baseline for AROS m68kemu, quantify the fixed arena cost, then investigate whether the same guest program can execute with the same 32 MiB arena at a different native address. The project owner will have the resulting evidence independently reviewed. Your job is to produce evidence, not to confirm the hypothesis at all costs.

Only publish research material to this repository. Use a disposable local checkout/worktree for upstream sources, experimental builds and patches. Do not modify existing user worktrees, change upstream repositories, open/update PRs, or merge upstream changes. Do not use external proprietary guest binaries/assets. If a prerequisite is missing, report it explicitly and continue only with meaningful independent work.

## Read in order

1. [Research rules](../AGENTS.md)
2. [Current architecture](current-architecture.md)
3. [R0 baseline source audit](r0-source-audit.md)
4. [R0.5 address-space independence and P1 design](r0-address-space-independence.md)
5. [Hypotheses](research-hypotheses.md), [host capabilities](host-memory-capabilities.md), [evaluation criteria](evaluation-criteria.md).

## Execution sequence

### A1.0 — discover and freeze the environment

- Locate existing AROS builds/SDKs and suitable runtime environments without changing user worktrees. Prefer x86_64 Unix-hosted AROS with Moira, no JIT and no external chipset. Record actual memory provision, CPU, backend, build configuration, toolchain, host OS, relevant environment settings and exact source revisions. Distinguish host process, native AROS allocator and guest context.
- Use upstream [d96306948f915be86de7628784408d8e57e6074c](https://github.com/aros-development-team/AROS/commit/d96306948f915be86de7628784408d8e57e6074c) if buildable. If not, record attempted build, reason and actual chosen revision; repeat the relevant static audit at that revision. Do not silently mix sources.
- Locate and run the existing m68kemu host-side tests if available. Label them as unit/host-side tests rather than AROS runtime evidence. Establish how genuine guest programs can be run and accounted for on the target.
- Create a unique campaign directory under `results/A1/<UTC-date>-<target>-<short-revision>/`. Write and commit `PLAN.md` and `ENVIRONMENT.md` before experimental qualification. Record planned workloads, measurements, exclusions, resource limits, and how baseline/variant identity will be verified. Use a new campaign identifier for substantially changed source/platform/design, retaining earlier results.

Gate: if no genuine AROS runtime can be accessed, do not advance as though runtime evidence exists. Publish attempted commands, outputs and exact blocker. Host analogues, if useful, belong under an explicitly labelled supplementary experiment and never replace the runtime baseline.

### A1.1 — R0 runtime baseline (unchanged implementation)

Use genuinely separate contexts (not merely related tasks within one context). Verify actual context identity and lifetime. In a controlled run, measure before create, after create, after guest allocation without touching payload, after explicit touches, after guest free, and after complete teardown. Include a warm baseline/control where no guest runs, to distinguish unrelated background activity. Prefer external measurement; if internal instrumentation is indispensable, use the same minimal, separately recorded instrumentation in all experimental arms, and confirm that it does not change memory policy or guest behavior.

Workload matrix, subject to actual target capacity:

| ID | Workload | Purpose |
| --- | --- | --- |
| B01 | Minimal original guest, startup/exit | Fixed cost, teardown |
| B02 | Allocation, touch, free at a few small/medium/large admissible sizes; repeated reuse | Demand and backing/accounting separation |
| B03 | Chip/Fast requests and guest free/largest/total queries | Guest memory semantics |
| B04 | 1, 2, 5, 10 simultaneously live independent contexts, bounded by native capacity | Per-context cost and scaling |
| B05 | Parent and related guest task sharing an allocation; normal teardown | Context identity and lifetime |
| B06 | Deterministic original guest CPU and native I/O workload | Establish contract fixtures for P1 |
| B07 | Representative supported native library calls and clipboard transaction (if runtime offers the service) | Existing integration behavior |

Do not exhaust the host to create artificial conditions. Stop the scaling series at a safe documented resource limit. Report unavailable workloads or services separately, not as passes.

Measurements (bytes, not ambiguous MB):
- Main arena requested, actual native allocation/accounting, other context metadata and engine/chipset memory when applicable.
- General and low-address native allocator counters before/after each phase. Document whether counters include one another; never sum overlapping pools.
- Guest memory by type: free, largest, total, known live requested bytes.
- Resident/committed memory where the target exposes a meaningful measure; explain scope and granularity, e.g. whole host process versus one context. Label unavailable metrics, not zero. Native allocation is not synonymous with physical residence.
- Initialization, execution, native transition and teardown times separately, measured with a documented timer. Keep timings and counters tied to the same run identity.
- Observable result, allocation failure, return status and lifecycle outcome.

Start with a small pilot (suggested 5–10 repetitions) to establish feasibility and noise, then freeze the definitive run design; aim for 30 independent paired repetitions on feasible high-priority comparisons. This is guidance, not a statistical guarantee. Record actual sample sizes, exclusions and why they were needed. If time/resources are limited, publish partial evidence and label its strength honestly. For definitive performance comparison, predefine numerical materiality margins and a confidence/uncertainty reporting method after the pilot but before looking at candidate timing results. Treat these as proposed research gates, not user-approved final tradeoffs.

Gate: record baseline observations and reproducibility, including any inherited failures. Do not silently repair baseline failures. If essential measurements remain unavailable or unstable, qualify only the unaffected contracts; state what remains blocked.

### A1.2 — P1 native placement (one variable)

Create a minimal experimental variant in a disposable local tree. Keep the guest arena size, clear semantics, guest allocator, guest layout, engine configuration and workloads unchanged. The sole experimental variable is native arena placement policy as described in R0.5. Preserve normal native accounting. Save the exact reviewable delta in the research repository, not a modified upstream branch.

Compare original low-address policy and the alternative placement policy, recording the actual native base and end. Group observations by the whole allocated span: below 2 GiB, 2–4 GiB, above 4 GiB, and any straddling span separately. An unconstrained allocation that happens to be low is not a high-placement test. If the target cannot supply a suitable high placement through supported/accounted allocation, mark that class untested. Do not bypass allocator accounting or destabilize the machine to force a result.

Run the same deterministic contract workloads under both arms. In addition to baseline fixtures, exercise supported guest loading/relocation, stack, guest pointer round-trips and native buffer operations, native handles/shadows and supported asynchronous operation completion. Use original minimal programs; test only semantics exposed by the selected revision. Compare actual output data, not just exit codes. Include teardown and accounted release. Record relevant compatibility and execution costs.

Gate: for each placement/configuration classify PASS, FAIL, INCONCLUSIVE, BLOCKED or NOT RUN, with evidence links. Passing requires equivalent tested observable behavior, no unexplained new failures, proper accounting/lifetime and no additional payload-copy path; performance evidence has its separately preregistered threshold. No single test proves universal compatibility. If the variant is not viable, report the negative finding and identify which contract requires investigation, without silently expanding scope to fix it.

### A1.3 — bounded follow-up, only if feasible

- If A1.2 has meaningful interpreter evidence, repeat placement qualification for the existing JIT on the correct pinned configuration; treat chipset integration as a separate reference and configuration. The prior Kaffeine development reference is [15e74446d80d7adb51dac079f53a82dde0ae94dd](https://github.com/kaffeine1/kaffeine/commit/15e74446d80d7adb51dac079f53a82dde0ae94dd). Never infer that it represents upstream. Repeat on AArch64 hosted if a suitable environment is already available.
- Inventory actual target-specific reserve/map/unmap/release/accounting capabilities for R1, with source citations and exact revisions. If undertaking a minimal standalone qualification probe, preregister expected outcomes and use supported native interfaces, isolated research environments and modest resources. Distinguish capability evidence from integration in m68kemu. A Linux-only mapping experiment is not proof of AROS support.
- Do not start a paged/segmented memory implementation or dynamic Fast RAM allocator in this campaign. Do not change chipset RAM capacity, address namespace, ABI or clipboard implementation. Those design decisions require review of A1 evidence.

## Publication contract

Create these artifacts in the campaign directory, recording incremental progress:

| Artifact | Required contents |
| --- | --- |
| PLAN.md | Frozen baseline, comparators, intended evidence, workloads, gates, exclusions; dated amendments with reasons, no retroactive threshold changes |
| ENVIRONMENT.md | Exact source SHAs, worktree/build identification, platform/backend, tools, commands and runtime setup |
| REPRODUCE.md | Commands to build, run and collect evidence; expected outputs; dependencies; cleanup; honest prerequisites |
| RESULTS.md | Concise report, baseline vs candidate comparison, actual placements, sample sizes, results, costs, failures and uncertainties |
| raw/ | Original run-level logs and machine-readable data, including failures and skipped runs; retain provenance |
| scripts/ | Original workload/measurement/analysis sources and build/run scripts, where created |
| patches/ | Minimal experimental source deltas (if any), exact base revision and instrumentation differences; not a replacement upstream tree |
| verdicts.csv | One row per tested contract/configuration with expected/actual outcome, verdict, run IDs and evidence path |

Use repository-relative links to raw evidence. Record all attempts, even if interrupted or unsuccessful. Do not publish usernames, secrets, personal paths or proprietary materials; document redactions and distinguish redacted logs from unchanged evidence. Avoid large binaries/build trees. Where an evidence file cannot be published, record why and how it can be reproduced.

For machine-readable runs, select a documented consistent schema. Minimum fields: run_id, UTC timestamp, source revision, build identifier, target, backend, chipset, arm, workload_id, context_count, phase, actual_arena_base, actual_arena_end, arena_requested_bytes, native_free_bytes, native_low_free_bytes, guest_mem_type, guest_free_bytes, guest_largest_bytes, guest_total_bytes, live_requested_bytes, resident_bytes, resident_scope, elapsed_ns, outcome, evidence_path. Use empty/NA for unavailable fields; never fabricate values. Explicitly define timing phase, counter scope, units and aggregation. A sample row is not an observation. Additional per-context rows/IDs are required when measuring multiple contexts.

## Independent review summary (mandatory)

Finish RESULTS.md with this table; fill with measured evidence or an explicit untested/blocked state:

| Hypothesis | Status | Evidence and limits | Next decision |
| --- | --- | --- | --- |
| H1 — unused fixed capacity | | | |
| H2 — elasticity without material execution cost | Not tested by P1 | | |
| H3 — capacity governed by native budget | Not tested by P1 | | |
| H4 — improved sharing | Existing bridge fixtures only unless separately measured | | |
| H5 — independent native placement | | | |

Also include: what was *not* demonstrated; what could falsify the interpretation; baseline issues versus new failures; whether additional experiments are justified; a list of artifacts and commits for the independent reviewer.

Update [results index](../results/README.md) with campaign identifier, source, actual status, summary link and known limitations. Commit research artifacts as work progresses and at campaign closure. Publish to this repository using the user's authorized Git workflow; if unable to push, report the local commit(s) and blocker. Do not claim publication without verifying it.

## Stop point

Stop after the A1 campaign and evidence publication (or documented blocker). A1 is complete as a research deliverable when its scope is honestly accounted for, not when every hypothesis passes. Request owner review before moving to R2 implementation of elastic backing. The independent reviewer should be able to inspect the raw observations, rerun workloads, separate proven behavior from assumptions and decide the next experimental step without relying on a chat transcript.
