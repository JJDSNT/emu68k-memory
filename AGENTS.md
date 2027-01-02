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

Follow the [consolidated roadmap](docs/roadmap.md) and preserve A1, A2 and the
accepted A3.1–A3.3 artifacts. Standalone x86_64 and AArch64 are the primary
architectural targets. The frozen hosted results provide complementary evidence.
Maintain the [results index](results/README.md) and record negative findings
and blockers. The [A3.4 extension](results/A3/2027-01-02-native-x86_64-robustness/RESULTS.md)
has reached its stop point for owner review. Further experiments, A4, R2, R3,
production kernel changes and upstream PRs require explicit owner authorization.
