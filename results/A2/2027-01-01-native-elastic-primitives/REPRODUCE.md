# Reproduce or independently audit

Read AGENTS and central SDK policy/workflow first. Exact inputs are in
ENVIRONMENT and raw/inventory.json; compiler/OS/kernel/volume provenance matters.
There is no new qualified reference pair or binary release in this publication.
Do not run another owner's scripts/build, modify central SDKs or boot shared
disks writable. Both original native workspaces and input images already existed.

The following describe the recorded execution, not permission to overwrite its
outputs or reset an expired budget. Scripts refuse replacing existing captures,
clients, prepared volumes and run directories. For fresh reproduction register
an owned workspace/campaign, preserve the pinned inputs/hashes and adapt paths
under a new preregistration. Do not start a full OS/toolchain build for a cache
miss. Each target has10GiB total workspace, new-phase 600s compilation, four
boots maximum/300s each, at most2compiler jobs, one native VM at a time.

1. Run scripts/inventory.py before compilation; it hashes existing boot/SDK/
   volume/compiler/library inputs, records numbered source contracts and compares
   AArch64 critical baseline blobs. scripts/register.py updates only the two
   owned registry rows under its central lock. guards enforce disk/memory/source.
2. Use capture.py for every command. prepare.py TARGET clients compiles the
   original C observer and existing upstream JIT probe with serial-only adaptation
   and a native-span log (patch in patches/). Exact compiler commands/hashes are
   raw001/002. The missing PC library is built with prepare.py x86_64 jit, only
   workbench-libs-m68kjit, raw003. Existing AArch64 library is reused.
3. prepare.py TARGET volume snapshots the previous owned read-only prepared base
   once per fixture, injects clients/library/startup, checks unchanged input and
   freezes it. Runs use qcow2 overlays; there is no full image copy per run.
4. Execute primary, replica1 and replica2 as frozen in PLAN/REPLICATION-PLAN.
   Startup runs pilot5then30 only if the pilot succeeds, then the JIT test and an
   independent pipeline-complete marker. Failure paths explicitly Quit; no reliance
   on guest poweroff to abort dependent tests.
5. The fourth physical-replacement diagnostic was separately frozen before compile:
   prepare_replace.py TARGET builds a distinct observer/base with the reuse witness;
   run ID replacement selects it. Old bases/client hashes are preserved.

Recorded run pattern (unique IDs, no overwrite):

```sh
rtk proxy python3 results/A2/2027-01-01-native-elastic-primitives/scripts/capture.py UNIQUE-ID --timeout 330 -- python3 results/A2/2027-01-01-native-elastic-primitives/scripts/run.py x86_64 primary
```

Change target to aarch64 for the independent native raspi3b instance. QEMU args
and boot inputs are retained per run. The runner terminates only its own process
group after the pipeline marker or deadline and captures serial/lifecycle output.
Expected SIGTERM after completion is a harness action, not a native shutdown PASS.
Transport completion alone does not accept scientific checks.

Offline audit, without compiler/QEMU/SDK/image:

```sh
rtk proxy python3 results/A2/2027-01-01-native-elastic-primitives/scripts/analyze.py
rtk proxy sha256sum -c results/A2/2027-01-01-native-elastic-primitives/CHECKSUMS.sha256
```

Checksum names are repository-relative. analyze.py independently recomputes all
counter transitions, spans, per-boot sample sets, first-use retention, alias
translation mismatches, distinct replacement witness and actual JIT counters,
then deterministically regenerates derived CSV/JSON. Raw snapshots include all
stages, not just PASS labels. Timings are descriptive TCG ticks converted using
each actual native ReadEClock frequency. No hardware/noninferiority assertion.

For release, source/byte checks also verify all earlier campaign checksums and
unchanged original/prepared native images. Generic page allocation, invalid
partial frees, unowned addresses, DMA, unmapped accesses and new guest/JIT
providers are absent from these probes by design.
