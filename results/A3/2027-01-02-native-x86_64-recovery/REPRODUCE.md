# Reproduce the A3.5 comparison

Scope and bounds are in the [preregistration](PLAN.md), recorded in
research commit `094ed18`. Use the registered owned PC SMP source/build
and the immutable inputs from [A3.4](../2027-01-02-native-x86_64-robustness/REPRODUCE.md).
The PC kernel revision was `d96306948f915be86de7628784408d8e57e6074c`.
The preflight found the original boot kernel, frozen A3.4 candidate and
the reference FAT disk already present. Neither a new toolchain nor a
full native build was necessary. QEMU 8.2.2 uses i440fx-8.2, multithreaded
TCG, two vCPUs and 768 MiB. Linux WSL2 6.18.58.1 was the experiment host.

1. Register the workspace under the central lock and run the 10 GiB disk
   guard. Prepare the cumulative [patch](kernel.patch) on the clean pinned
   source. Alternatively, start with the exact A3.4 patch applied and a
   branch named `codex/a35-native` and run `python3 prepare.py` from this
   directory. The patch it generates must match the published copy.
2. In the owned build run `make -C .work/a2-native-x86_64-codex/build -j2 kernel-pc-x86_64-kernel-compress`
   from the repository root with the registered toolchain. The first
   build emitted an integer-to-pointer conversion warning in the aligned
   path. The explicit cast was added before freezing the tested kernel,
   and both build logs are retained.
3. Run `python3 probe_edits.py` to verify generation of `probe.c` from the
   frozen A3.4 source. Run `python3 run.py prepare` to compile one static
   probe, freeze the A3.5 kernel, verify the frozen A3.4 kernel identity,
   and stage three read-only copies of the reference FAT snapshot. Use a
   fresh output directory and fresh staging paths for a new experiment.
4. Boot sequentially using `python3 run.py ARM RUN-ID`. The actual order
   was baseline-1, a34-1, a35-1, a34-2, a35-2, baseline-2,
   a35-3, baseline-3, a34-3. The arm is the ID without the numeric suffix.
   Each run creates a COW overlay, captures hashes and the complete QEMU
   command, and stops at the marker or 300 s. Host SIGTERM after the
   marker is expected. A scientific pass requires checked metrics and
   zero probe failures.
5. Run `python3 analyze.py` offline. Compare its JSON with
   [measurements.json](measurements.json). From this directory,
   `sha256sum -c CHECKSUMS.sha256` verifies the artifacts.

The QEMU and serial files preserve their recorded bytes. Build and staging
logs represent literal home paths as `$HOME`. Counter units in the serial
capture are bytes. Timing ticks are interpreted using the frequency from
each boot's BEGIN record. Each manifest records the exact boot inputs.
