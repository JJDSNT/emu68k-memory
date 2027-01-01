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

Campaign A1 has reached independent review. When the owner asks an agent to continue, use [campaign A2 — native memory capabilities and placement qualification](docs/agent-execution-plan-a2.md) as the current work order. Preserve A1 and its original plan/evidence. Follow A2's staged gates, independent work items, evidence format and stop point. Apply the [native-reference amendment](docs/a2-native-reference-amendment.md): standalone x86_64 and AArch64 are the primary architectural targets; hosted is complementary, not the architectural reference. Preserve the frozen hosted campaign and its partial results. Prioritize native memory capability qualification; clipboard/JIT/environment blockers must not halt independent research. Maintain [results index](results/README.md). Publish findings, including negative results and blockers, before requesting independent review. No production elastic-memory implementation or upstream change is authorized; stop before R2 until the owner reviews A2 and agrees to the next campaign.
