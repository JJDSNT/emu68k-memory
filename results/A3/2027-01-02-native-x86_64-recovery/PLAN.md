# A3.5 preregistration

Research baseline 754151915876349e53bac8ab6c5d70ad7b55bcfd, AROS
d96306948f915be86de7628784408d8e57e6074c. Reuse the registered PC SMP source,
incremental build, compiler, SDK, read-only FAT disk, and original and
A3.4 frozen boot kernels. Use the 768 MiB, two-CPU standalone TCG fixture.
Run three arms: original, frozen A3.4 aligned, and A3.5. Use one probe and
the same ordinary workload. Use private calls only where supported.

- Audit every in-tree consumer of the shared PC hierarchy and record why
  the present preflight assumes tables cannot disappear. Restrict
  experimental ownership to the previously guarded, initially absent
  PML4 slot. Detach empty descendants only under the native table lock.
  Reuse synchronous local/remote invalidation before releasing donors.
  Retain conventional and boot table ownership policies.
- Measure cold live and post-release free/largest counters, fixed registry
  bytes, sequential sparse waves and retained state with live neighbors
  in the same PT, PD and PDPT. Measure steady state with and without a
  retained live branch. Compare bytes to the expected hierarchy.
- Use the native TLSF alignment callback, free lists and accounting.
  Qualify direct placement in a bounded private TLSF arena with mixed
  feasible/infeasible holes below the A3.4 staging threshold. Compare
  old and new placement on that same layout, verify clears, sentinels,
  pointer alignment, refusal and coalescing. Keep ordinary entry points
  and heap policy stable.
- Exercise two simultaneous CPU-pinned callers, active alias integrity,
  rollback after an injected partial pool fill, and injected early
  termination of the mapper after installing parent tables, followed by
  retry. Keep memory pressure bounded. Never access an unmapped alias
  intentionally. Separate genuine allocator refusal, controlled
  failpoints and untested multi-page transactions.
- Compare original, A3.4 and A3.5 with the same conventional workload,
  using medians and ranges by boot. TCG timings are descriptive. Record
  source size, runtime metadata and unresolved production contracts.
  Review the pinned AArch64 implementation from source only.

Bounds: existing owned build, central 10 GiB guard, two jobs, one VM at a
time, three primary boots per arm up to 300 s each. Keep diagnostic failed
attempts separately, and amend the bounds before any supplemental
workload. Scope ends at A3.5, with owner review before A4, R2 or R3.
