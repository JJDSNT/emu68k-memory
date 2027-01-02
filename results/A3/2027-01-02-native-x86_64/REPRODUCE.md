# A3 reproduction and audit

Use the reviewed A2 native PC SDK/compiler, boot inputs and isolated dataset
recorded in the [A2 environment](../../A2/2027-01-01-native-elastic-primitives/ENVIRONMENT.md).
Source remains pinned at d96306948f915be86de7628784408d8e57e6074c. Register
the owned workspace under the central lock before building or testing. Run
the central disk guard with a 10 GiB cap. Use a separate task branch in the
existing owned native source and build. The source phase assumes that base
tree is clean and the task branch is named `codex/a3-native`.

1. Run `prepare.py` in this directory using Python. It derives the research
   patch from the original mapper and the private fixture sources. Compare
   its patch to the published `kernel.patch`.
2. Build only `kernel-pc-x86_64-kernel-compress` with two jobs in the owned
   PC build. This target rebuilds the PC kernel package and required build
   dependencies. The recorded build initially failed on a void-pointer
   field access. The successful retry casts to the existing PML4 type.
3. Run `python3 run.py prepare` against the existing read-only A2 FAT
   snapshot and the candidate kernel. The first probe compilation failed
   because KernelBase was defined static despite the SDK's extern declaration.
   The successful retry uses the SDK linkage. Logs for both failures remain.
4. Run the six boots sequentially with `python3 run.py ARM RUN-ID`, using
   baseline-1, candidate-1, candidate-2, baseline-2, baseline-3, candidate-3.
   Each boot uses a new qcow2 overlay and stops at a terminal marker or
   300 seconds. The runner's switch to the test kernel is bound to its hash.
   Use the raw serial result to determine scientific status. Host SIGTERM
   after the marker is the expected end of the harness.
5. Run `python3 analyze.py`. Offline analysis needs no AROS environment.
   It checks the counters, boot sets, stage verdicts, and allocation samples
   before deriving timings. `CHECKSUMS.sha256` uses repository-relative paths.

Raw serial logs preserve the emitted bytes. Build and preparation logs replace
the literal home prefix with `$HOME`. Native counter units are bytes and timer
units are ticks at the frequency emitted in each BEGIN record. Report scope
and exclusions are in [RESULTS.md](RESULTS.md).
