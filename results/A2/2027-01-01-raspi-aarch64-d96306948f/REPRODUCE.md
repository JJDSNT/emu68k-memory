# Reproduce native AArch64 exploratory qualification

Read AGENTS and central SDK policies; register an owned workspace before any
creation/test. Need QEMU8.2.2/mtools, existing GCC16.2/binutils2.47, experimental
control kernel/BSP/DTB and SD image with hashes in raw/existing-native-manifest.
Exact source-to-binary correspondence is unqualified; do not relabel this as a
d96306948f or centrally qualified image. Source inspection is separately pinned.

`scripts/existing_native.py prepare` selects the control Developer include/lib
through an explicit owned sysroot, compiles only the original C observer,
records a link map, snapshots boot files and one sparse SD base, injects startup,
verifies the original hash/mtime unchanged and freezes the owned base read-only.
It refuses replacing an existing preparation. Do not execute the other owner's
build/boot scripts. No full image copy per run; no new toolchain/OS build.

```sh
rtk proxy python3 results/A2/2027-01-01-raspi-aarch64-d96306948f/scripts/capture.py NEW-ID --timeout 330 -- python3 results/A2/2027-01-01-raspi-aarch64-d96306948f/scripts/existing_native.py run --run-id NEW-RUN
```

Only one native VM at a time;10GiB budget and host memory/disk guard, max5boots
of300s, no network/fixed port. QEMU raspi3b/TCG1GiB, serial0 null/serial1 file,
native kernel/DTB/BSP, SD qcow2 overlay. Startup runs pilot5, then repeat30 only
if the pilot succeeds. It does not run mappings or guest/JIT placement.
End-of-observer markers and row checks establish execution; VM timeout alone
is not a memory failure or proof of guest shutdown.

Independent audit, without VM/compiler:

```sh
rtk proxy python3 results/A2/2027-01-01-raspi-aarch64-d96306948f/scripts/analyze_native.py
rtk proxy sha256sum -c results/A2/2027-01-01-raspi-aarch64-d96306948f/CHECKSUMS.sha256
```

Analyzer recomputes all cycles, span lengths, charge/recovery and constraints,
then regenerates derived CSV/JSON. Checksums use repo-relative paths. The
published manifest identifies prerequisites; no qualified binary SDK is shipped.
