# Research operating rules

AROS toolchains, SDKs and working rules live in `~/aros-sdk` (its own git
repository). Follow `~/aros-sdk/POLICY.md` and `~/aros-sdk/WORKFLOW.md`; read and
update the local `~/aros-sdk/WORKSPACES.md` registry under its lock before
creating, switching, building in, testing with or deleting AROS workspaces or
shared resources. Work only in agent-owned directories; qualified pairs and
reference images are read-only.

- Owner: Jaime Dias. This is an independent investigation, not an upstream implementation commitment.
- Preserve the existing AROS, m68kemu, m68kjit and Rigel designs until evidence supports a change. Attribute upstream work to its documented authors.
- Separate observed source facts, reported results, hypotheses, experimental results and proposals. Pin source revisions, record dates, platform, configuration and test commands. Never present an estimate as a measurement.
- Start from a baseline and explicit contracts. Compare alternatives against the same workloads. Record negative results, limitations and meaningful costs; do not hide regressions.
- Prefer simplicity, correctness, and pay-for-use. Avoid unnecessary abstraction. Maintain guest semantics, native accounting, pointer stability, buffer lifetime, and performance.
- No assumption of 4 GiB usable guest RAM merely because the address space is 32-bit. Preserve compatibility and reserved ranges.
- Do not modify other repositories or create, update, or submit upstream PRs without the owner's explicit agreement. Research commits in this repository are separate from such authorization.
- Before experiments, record the exact baseline, intended evidence, acceptance gates and exclusions. Use original minimal test programs or appropriately licensed workloads. Keep research reproducible. Do not introduce proprietary assets.

## Active research assignment

When the owner asks an agent to continue this project, use [campaign A1 execution plan](docs/agent-execution-plan.md) as the current work order. Follow its staged gates, evidence format and stop point. Maintain [results index](results/README.md). Publish research findings, including blockers and negative results, before asking for review. Do not proceed to elastic-memory implementation until the owner has reviewed the A1 evidence and agreed to the next campaign.
