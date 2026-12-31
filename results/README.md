# Research campaign results

This is the evidence index. A plan is not a runtime result. Keep completed, partial, inconclusive, failed and blocked campaigns visible.

| Campaign | Target / source | Status | Report and raw evidence | Limitations |
| --- | --- | --- | --- | --- |
| A1 / `2026-12-31-linux-x86_64-d96306948f` | x86_64 Unix-hosted, Moira; module `d96306948f915be86de7628784408d8e57e6074c`, OS/SDK `d02e9b6ff6995d89244e7621ce4c677b41a05307` | Closed for review; partial functional qualification; P1 overall INCONCLUSIVE | [Report](A1/2026-12-31-linux-x86_64-d96306948f/RESULTS.md), [plan](A1/2026-12-31-linux-x86_64-d96306948f/PLAN.md), [reproduce](A1/2026-12-31-linux-x86_64-d96306948f/REPRODUCE.md), [raw/schema](A1/2026-12-31-linux-x86_64-d96306948f/raw/README.md), [publication](A1/2026-12-31-linux-x86_64-d96306948f/PUBLICATION.md) | Fixed native cost measured; selected original guests pass at actual arenas above 4 GiB. Clipboard fails both arms; graphics fallback, coarse timing, finite within-boot repetitions; performance/JIT/chipset/AArch64/native VM APIs unqualified. No elasticity implementation. |
| A2 / `2026-12-31-linux-x86_64-d96306948f` | x86_64 Unix-hosted, Moira; same module and qualified OS/SDK as A1 | In progress; native allocation cycles and baseline timing pilot collected | [Preregistration](A2/2026-12-31-linux-x86_64-d96306948f/PLAN.md), [environment](A2/2026-12-31-linux-x86_64-d96306948f/ENVIRONMENT.md), [timing amendment](A2/2026-12-31-linux-x86_64-d96306948f/TIMING-PLAN.md) | Accounted ordinary allocation is distinct from stable reservation/incremental backing; no elasticity implementation. Other targets require suitable runtimes. |

When executing a campaign, add a row for each actual campaign directory. Link its RESULTS.md (including raw evidence links), PLAN.md and REPRODUCE.md. Record exact revision and actual platform. Do not overwrite evidence from earlier runs. Keep status up to date and distinguish measured results from hypotheses.
