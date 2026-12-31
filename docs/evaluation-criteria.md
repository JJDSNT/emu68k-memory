# Evaluation plan

Status: proposed, no runs yet. Numbers below are measurement design, not results.

## R0 — establish the baseline

1. Pin an upstream AROS revision and the separate development revision used for comparison. Record platform, backend (Moira or selected JIT), chipset state, build flags, and native memory conditions.
2. Measure empty/minimal context startup, allocation, steady state, high-water mark, and teardown. Distinguish guest logical arena, used guest bytes, native-accounted bytes, resident/committed backing where observable, metadata, engine/cache, and optional chipset costs.
3. Use original small workloads: allocate/touch/free with varying sizes, repeated reuse, mixed Chip/Fast requests, child task sharing, representative native I/O buffers and concurrent contexts. Then select lawfully available real applications to confirm relevance.
4. Record baseline maximum guest allocation, largest available block, allocation failures, release behaviour, startup time, guest execution time, and native transition time. Measure both with and without JIT and chipset where appropriate.

## R1 — host capability qualification

Determine which native target operations can support a stable range, reversible accounted backing, and correct buffer lifetime. Qualify separately on x86_64 and AArch64, hosted and native. Record missing capability as a finding, not as a reason to claim equivalence using a different platform.

## R2 — compare constrained alternatives

Choose candidates based on R0/R1 findings; freeze the experimental design before measuring. Start with the smallest change that addresses a measured limitation. Test normal, memory-pressure, fragmentation, repeated lifecycle and concurrent scenarios. Compare alternatives against the unchanged baseline on identical workloads.

## R3 — integration and resource semantics

Measure where sharing avoids redundant copies in existing host-service crossings and where conversion or copying is essential. Confirm identical observable guest behaviour, stable references, and correct release after native operations finish. Include clipboard and I/O service observations, but distinguish them from the specific physical-memory backing question.

## Evidence table to populate

| Metric | Fixed baseline | Candidate | Difference | Status |
| --- | --- | --- | --- | --- |
| Native-accounted initial memory per context | TBD | TBD | TBD | Unmeasured |
| Resident/committed initial memory (where observable) | TBD | TBD | TBD | Unmeasured |
| Guest allocation high-water mark and native peak | TBD | TBD | TBD | Unmeasured |
| Recovered native memory after frees and teardown | TBD | TBD | TBD | Unmeasured |
| Largest usable guest allocation and growth | TBD | TBD | TBD | Unmeasured |
| Startup and JIT/interpreter throughput | TBD | TBD | TBD | Unmeasured |
| Native-service buffer copies/transition latency | TBD | TBD | TBD | Unmeasured |
| Compatibility and lifetime test verdicts | TBD | TBD | TBD | Unmeasured |

## Decision criteria

- Demonstrate material memory-efficiency improvement in relevant workloads, and demand-driven capacity beyond the old arena limit where supported.
- No unexplained compatibility failures, accounting defects, stale aliases, or resource-lifetime regressions relative to baseline. Identify inherited failures separately.
- No materially inferior steady-state performance or startup cost without a quantified and accepted tradeoff. Predefine numerical thresholds after measuring baseline variability and before comparative qualification.
- Preserve the public execution contracts and do not claim support for untested targets.
- Document uncertainty, sample sizes, repeated results and tradeoffs. If an approach fails, record the result and revisit the hypotheses.
- Upstream communication or proposed changes require explicit project owner agreement and adequate evidence.
