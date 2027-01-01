# A2 standalone AArch64 preregistration

2027-01-01 UTC. Second primary native target under the native-reference amendment
at186c6f6, separate from x86_64 and frozen hosted evidence. Source/OS/module
d96306948f915be86de7628784408d8e57e6074c; do not infer memory contracts from hosted
or x86_64. Native AArch64 source has hardware mapping, but public range ownership
and active allocator/page initialization must be established independently.

Recheck qualified pairs and runtime first. The central raspi-aarch64 candidate
2026-12-24-8ccf1f6826-gcc16.2 is explicitly unqualified, not current, with no
reference image. Its existing compiler may be inspected read-only; a bounded
own standalone build is allowed only if it supplies a usable matching compiler
without a new toolchain build and supported boot prerequisites can be identified.
No other agent's experimental tree/image, pair promotion or target gating override.

First complete native source trace: USE_MMU, kb_PageSize, MemHeader/TLSF setup,
physical/virtual translation, map/unmap, TLB synchronization and page-table costs.
Determine whether existing native mapping test is supported on this target.
If a suitable isolated build/boot can be made in the shared total research
budget, freeze exact raspi board/CPU/firmware/boot configuration and runtime
before native measurements. Ordinary allocation pilot5/repeat30 and any owned
mapping test follow the same correctness/accounting questions as x86_64, with
target-specific implementation and observed granularity. No common-window probe
before supported reserve ownership, accounted backing and reclamation contracts.

Bound: one registered owned .work/a2-native-aarch64-codex build if created,
10GiB, two compiler jobs, no simultaneous native VM, no more than3600s build
and five300s boot attempts. No new toolchain/SDK promotion, global mapping,
guest allocator, R2 or upstream implementation. Stop an unsupported progression,
retain blockers and smallest prerequisites/cost estimate, continue independent
source evidence and publish the full A2 artifact/limitation contract for review.
