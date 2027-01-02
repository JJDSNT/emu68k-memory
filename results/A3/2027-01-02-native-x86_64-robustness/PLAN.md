# A3.4 extension preregistration

Reference ccb64062cbf873be4066491ce1f0074e897b5faa, AROS d96306948f915be86de7628784408d8e57e6074c.
The original preregistration is in research commit `0c513fa`.
Reuse the PC i440fx 768 MiB two-CPU standalone TCG fixture, original A2
kernel and immutable disk, and the registered A3 build. Three arms use an
identical probe: original, A3.4 padded payload, A3.4 aligned payload. The
latter two use one private variant kernel with allocation mode per request.

- Align 4 KiB payload through the existing TLSF callback and Exec locks. Audit
  split size, header flags and charging before calling it. Keep ordinary paths
  unchanged. Compare isolated warm commit/decommit charges, including metadata
  overhead, and restore free counters. Record transient requirements separately.
- Within each candidate boot, touch eight 1 GiB-spaced regions, repeat 256
  reserve/map/unmap/release cycles there, and then touch eight new regions.
  Record cold table retention and subsequent drift. Retain the existing
  kernel table policy for this test.
- Run two CPU-pinned Tasks with overlapping lifetimes and retryable contention.
  Keep global try-serialization as the first control and measure BUSY events.
  Exercise concurrent conventional allocation, reserve, commit, decommit and
  release callers. Inject one pre-allocation failure and one failure after a
  successful map, verifying rollback and a retry. No deliberate unsafe mapper
  failure or unowned address access.
- Mixed application-shaped lifetimes use deterministic small, medium and larger
  allocations and alternating release order. Add bounded pressure of up to
  192 MiB and record both native free/largest and a virtual hole that blocks a
  request but admits a separate extent. These are proxy workloads, not real
  applications. Compare the same workload on all arms.
- Compare ordinary allocation outcomes and descriptive ReadEClock timings with
  fresh boots, full counter recovery and variation between boots. No hardware
  noninferiority claim from this study. Separate reused code, private diff and
  remaining production work.

Bounds: one owned build, 10 GiB guard, one VM at a time, two compiler jobs,
20 minutes for kernel/probe preparation and at most nine boots of 300 s.
Preserve earlier evidence and failures. Scope ends at A3.4. No A4 or R2/R3,
public ABI, automatic page faults, DMA, or upstream PRs.

## Supplemental pressure overlap

After round one confirmed the main workloads completed, add at most two boots
of 300 s, one per candidate allocation mode, to overlap the same two-CPU
workload with the 192 MiB held allocation. Keep the nine primary boots and
their binary unchanged. Generate a separately hashed probe and image per mode,
reuse the exact same candidate kernel, and exclude the supplemental boots from
timing comparisons. Both workers must complete their 128 cycles with observed
contention, and native free memory must recover after the held allocations are
released.

## Matched conventional-path follow-up

The primary rounds showed higher elapsed time in the candidate pressure
batch. The candidate had already exercised its private mappings at that point.
Run three matched pairs (six fresh boots, at most 300 s each) with the immutable
baseline disk and its probe mode on both kernels. Alternate pair order and
change only the kernel, so neither arm invokes the private mapping fixture.
Compare the same batches, reporting these results separately from the primary
rounds. This isolates kernel selection from earlier exercise of private
mappings. It does not recreate their impact on allocator history or RAM layout.
