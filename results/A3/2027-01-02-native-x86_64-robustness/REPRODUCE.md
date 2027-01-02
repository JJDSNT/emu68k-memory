# Reproduction and audit

Use the registered Codex-owned native PC build and the qualified PC
toolchain, SDK and immutable disk and boot inputs documented by the
[A2 environment record](../../A2/2027-01-01-native-elastic-primitives/ENVIRONMENT.md).
The target runs standalone AROS PC SMP on QEMU 8.2.2 with multithreaded TCG,
two vCPUs and 768 MiB. The host was x86_64 Linux 6.18.58.1 under WSL2.
See each run manifest for the full command, module hashes and image hash.
The standalone AROS source revision is
`d96306948f915be86de7628784408d8e57e6074c`.

At preflight the owned PC source and incremental build, PC SDK/compiler,
original boot modules, immutable A2 FAT image and frozen A3 candidate were
already present. The experiment reused them and built only the kernel
target and two probe variants. The AArch64 and hosted workspaces were
outside the experimental run.

1. Register the owned workspace under the central lock. In the existing
   source and incremental build, prepare the candidate on a task branch.
   Apply the cumulative [kernel patch](kernel.patch) to the clean pinned
   source, or run `python3 prepare.py` against that source with the exact
   previous A3 patch already applied and branch `codex/a34-native`.
2. Run the central disk guard with the 10 GiB cap. Build
   `make -C .work/a2-native-x86_64-codex/build -j2 kernel-pc-x86_64-kernel-compress`
   from the research repo root with the registered toolchain. Capture the
   linked kernel and check it against the recorded fixture hash where the
   same inputs and deterministic build output are available.
3. In this results directory run `python3 run.py prepare`. It stages three
   immutable inputs using the native SDK and copies of the reference FAT
   image. The original boots use the original kernel. Padded and aligned
   use the same A3.4 binary. Keep any existing artifacts in place when
   reproducing, and use a fresh results output and staging directory.
4. Run the nine primary boots sequentially with `python3 run.py ARM RUN-ID`.
   The order is baseline-1, padded-1, aligned-1, padded-2, aligned-2,
   baseline-2, aligned-3, baseline-3, padded-3. The arm is the ID without
   the trailing count.
5. Run `python3 run.py prepare-pressure` and run the `padded-pressure` and
   `aligned-pressure` arms once each, with IDs ending in `-1`. The preparation
   moves the existing worker phase inside the held-allocation phase and
   records the resulting source, probe binary and image hashes.
6. Run the `original-matched` and `candidate-matched` arms three times each.
   Pair order is original/candidate, candidate/original, original/candidate,
   with the pair number appended to each arm as the run ID. Both arms use
   the same probe in baseline mode and the exact same staged FAT image.
7. Run `python3 analyze.py` offline to validate boot identity, work completion,
   and counters and derive the timing summaries. Use
   `sha256sum -c CHECKSUMS.sha256` **from this evidence directory**.

Each boot uses a fresh disk overlay. A marker followed by host SIGTERM is
the normal harness stop. A scientific pass requires the checked outputs and
zero reported failures. Serial and QEMU captures preserve emitted bytes.
Build and preparation logs substitute `$HOME` for the literal home path.
See [plan and amendments](PLAN.md) for bounds and [results](RESULTS.md) for
interpretation.
