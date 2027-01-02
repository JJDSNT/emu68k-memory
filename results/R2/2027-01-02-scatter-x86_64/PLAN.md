# R2 scatter backing on standalone x86_64

Freeze R2 research commit `9a51deb` and AROS
`d96306948f915be86de7628784408d8e57e6074c`. Reuse the owned PC SMP build
and the frozen pre-diagnostic R2 runtime, FAT fixture and boot modules.
Use QEMU TCG, two vCPUs and 768 MiB, with one offline VM at a time.

- Compare the existing contiguous-donor prototype and the scatter
  prototype with the same guest, interpreter/JIT selections and native
  pattern. Fill native memory with 4 MiB blocks, release alternating
  blocks, and require the largest native extent to be smaller than the
  40 MiB guest request. Require both requests (40 MiB and 35 MiB), exact
  file bytes, live Chip marker, execution at the grown end, stable base
  and trim. Log the first physical discontinuity and donor counts before
  publication. Compare native counters and translated execution.
- Exercise an impossible request while a smaller extension is live.
  Require refusal, preservation of the live witness and successful
  release. Account donor padding, native records and table cost separately
  where the fixture exposes them.
- Separate declared Fast capacity, backed free bytes and backed largest
  fit. Quantify prospective backing separately. At this checkpoint the
  allocator may grow beyond the backed report. Treat that omission as
  an outstanding contract until prospective fit and auxiliary costs can
  be accounted for together. Require an immediate allocation of the
  reported largest without competing mutations.
- Compare cold and warm runs with otherwise identical configuration.
  Observe native counters around library open and each run, and use a
  separate guest-free native log witness before attributing recurrent
  deltas. Attribution to Michele's current investigation is a reported
  finding, independent of experimental results.
- Run the GNU Make baseline with bounded Lock-path tracing. Log native
  requester state before call and use a separate requester-suppressed
  comparison if practical. FAT's unsupported ACTION_FH_FROM_LOCK is a
  native limitation.

Keep kernel changes in the owned experimental tree for Kalamatee's
evaluation. The R3 work here is architectural preparation and qualification
design. No upstream PRs, production integration, A4, or R3 runtime claims.

The first fragmentation profile also starved the contiguous control's
initial 16 MiB span. Preserve those runs and add a second profile which
holds 24 MiB before filling native memory, then releases that block with
the alternating holes. Check that both arms start and that the observed
largest remains below 40 MiB.

Repeat the scatter arms with alternating 512 KiB blocks and no dedicated
bootstrap hole. Require the largest native extent to be smaller than
the preferred 2 MiB donor run and confirm that at least one append
uses more donors than the preferred-size partition.

If the 512 KiB profile starves engine-private allocations even when
guest bootstrap fits, preserve that negative result. Repeat with
1.5 MiB holes and retain the last allocation in the series to avoid
coalescence with the trailing free block. This gives the JIT's current
1 MiB executable buffer a fit while still requiring sub-2 MiB guest
donors. Check the actual largest extent before launch.

If the Make trace stops at an unassigned volume with requesters enabled,
compare suppressing the request for the Lock call with furnishing that
assign in the private boot fixture. Keep the program, makefile, and
RAM-backed working directory fixed.
