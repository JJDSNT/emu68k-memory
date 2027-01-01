# Reproduce and independently audit native x86_64

Prerequisites: Linux host/QEMU8.2.2, xorriso, mtools, nasm, the existing
GCC10.5/binutils2.32 compiler inputs named in ENVIRONMENT/raw001, AROS source
d96306948f and pinned submodules, plus the exact experimental FAT volume hash
in raw/existing-volume-manifest.json. No protected/proprietary test assets.
Artifacts are identified by hash; existing local paths alone are not provenance.
This repository publishes evidence/scripts, not a redistributable qualified SDK.

Read AGENTS.md and central SDK policies first, register an owned workspace under
the central lock, and pass disk/memory guards. Never build in another owner's
tree or modify a reference. scripts/common.py names the owned workspace and
immutable compiler; adapt paths in a new preregistered campaign if unavailable.

Preparation commands/configurations and all failures are in raw numbered command
JSONs. scripts/configure.py makes the owned compiler prefix, not a new compiler.
scripts/prepare_cache.py and cache_input.py select read-only archive inputs;
catalog submodules are pinned in raw013/023/024. The owned native source clone
stays at d96306948f. Record the source move/cache invalidation as raw014/018.
Build incrementally with scripts/build.py: kernel prerequisite modules, local
libatomic runtime, filesystem packages, bootstrap, shell and shellcommands.
scripts/build_clients.py compiles original observer/Shutdown/upstream smpmmap;
its final C++ link failure is retained, not a C++ smoke PASS. Respect the original
3600s wall limit; do not reset build-start.json to extend a running campaign.

The first ISO boot (raw038) is deliberately preserved as incomplete. For the
successful fixture, prepare one owned sparse snapshot with
scripts/prepare_existing_volume.py, verify unchanged original hash/mtime, then
run a unique ID (never overwrite existing captures):

```sh
rtk proxy python3 results/A2/2027-01-01-pc-x86_64-d96306948f/scripts/capture.py NEW-ID --timeout 330 -- python3 results/A2/2027-01-01-pc-x86_64-d96306948f/scripts/run_qemu.py NEW-RUN --existing-volume --command 'gated Startup-Sequence: pilot5, repeat30, smpmmap'
```

Only the prepared FAT Startup-Sequence executes; --command is descriptive for
this mode. QEMU uses our own decompressed native modules and a qcow2 overlay on
the owned read-only base. The original other-owner disk is never writable.
At most5boots/300s each, one native VM at a time, no network/fixed ports.
The original startup attempts poweroff on pilot failure; poweroff did not
terminate this VM. Both observers actually passed before mapping, so the
published progression met its gate. For any future fixture add an explicit
Quit after that failed-pilot poweroff attempt and freeze a new snapshot;
do not assume the old startup reliably aborts on failure. Serial completion,
CPU count and actual test rows, rather than QEMU exit alone, establish execution.
The second run reached all probe/mapping markers but the VM did not power off;
the runner terminated it at300s (exit124). Guest shutdown is unqualified.

For published evidence, no VM/compiler is needed to audit raw rows:

```sh
rtk proxy python3 results/A2/2027-01-01-pc-x86_64-d96306948f/scripts/analyze_native.py
rtk proxy sha256sum -c results/A2/2027-01-01-pc-x86_64-d96306948f/CHECKSUMS.sha256
```

The analyzer recomputes counts, actual spans, charge/recovery and worker results
from raw text and regenerates derived CSV/JSON. Checksums use repo-relative paths.
Finite repeat counts and QEMU emulation do not qualify hardware performance,
physical residency, sparse reservation or all SMP schedules.
