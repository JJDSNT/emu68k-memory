# Reproduction and honest prerequisites

Use a fresh checkout or a separately registered owned workspace, not another
agent's source/build. Read AGENTS.md and the central SDK POLICY/WORKFLOW/registry
first. The measurements were obtained with the exact qualified hosted pair
`2026-12-22-d02e9b6ff6-gcc10.5`; module source d96306948f; Moira 1efd69467c.
This repository does not redistribute the SDK or binary image. On a host lacking
that coherent pair, obtaining/qualifying it is a prerequisite, not an automatic
full toolchain rebuild. No independent-host restore qualification is claimed.

Dependencies: Linux x86_64, working unprivileged user/mount/PID namespaces and
overlayfs, Xvfb/xauth, Python 3.12, git, GNU make, host GCC/G++ 13.3, the pinned
AROS C/C++ SDK drivers (GCC 10.5), and sufficient storage under the central
disk check. Guest compilation needs no external Amiga binaries, NDK or m68k
compiler: the original generators emit explicit big-endian hunks.

Commands below start at the research repository root. `s` is the script
directory; keep the existing published raw files intact. The capture utility
refuses to overwrite an evidence name. For new measured campaigns, preregister
a new identifier and retain these results rather than replacing them.

## Regenerate the published analysis without running AROS

```sh
s=results/A1/2026-12-31-linux-x86_64-d96306948f/scripts
rtk proxy python3 "$s/analyze.py"
rtk proxy python3 "$s/verdicts.py"
rtk proxy python3 "$s/verify.py"
```

Expected: the same observation rows/summary/54 verdict rows and validation PASS.
These use the original captured data, not generated sample observations.
Checksums distinguish published originals from edits. Source fragments/code
versions used by earlier fixtures are also retained in research git history.

## Reconstruct disposable sources and builds

The registry helper adds only this checkout's `.work/a1-codex` row, under the
central lock; it never commits or publishes the local registry.

```sh
rtk proxy python3 "$s/register_workspace.py"
rtk proxy mkdir -p .work/a1-codex/source .work/a1-codex/build/host .work/a1-codex/stage-clients/C
rtk proxy bash "$HOME/aros-sdk/tools/disk-check.sh" "$PWD/.work/a1-codex" 10
rtk git -C .work/a1-codex/source init
rtk git -C .work/a1-codex/source remote add origin https://github.com/aros-development-team/AROS.git
rtk git -C .work/a1-codex/source fetch --depth=1 origin d96306948f915be86de7628784408d8e57e6074c
rtk git -C .work/a1-codex/source checkout --detach d96306948f915be86de7628784408d8e57e6074c
rtk git -C .work/a1-codex/source submodule update --init --depth=1 rom/m68kemu/Moira
```

Do not initialize unrelated binary-fixture/catalog submodules. The original
attempt used local alternate objects, hit partial-object issues, and then fetched
the complete selected snapshot. A direct shallow fetch above avoids depending
on private local source paths; original failed/interrupted attempts remain raw.

Confirm that central `current` resolves to the versioned pair above before
each builder; stop/re-freeze if it has changed. All recorded manifests here
resolved the same version. Qualified inputs remain read-only.

```sh
rtk proxy realpath "$HOME/aros-sdk/hosted-x86_64/current"
rtk proxy python3 "$s/build_module.py"
rtk proxy python3 "$s/build_probe.py"
rtk proxy python3 "$s/build_candidate.py"
rtk proxy python3 "$s/build_contracts.py" --legacy
rtk proxy python3 "$s/build_contracts.py"
```

Expected: baseline/candidate m68kemu.library, A1Probe-v2-baseline/candidate,
original A1Contracts-baseline/candidate and later A1Contracts-v2-baseline/candidate.
The legacy controller is reconstructed from research commit c66ad93; the current
one adds the separately selected heap-reuse fixture. Each comparison links one
identical controller object and changes only the memory-policy object. Exact
commands and observed hashes are in raw/017, 020, 022, 025, 027, 039. Embedded
build-time/debug path strings can change on rebuild; semantic reproducibility
is not a promise of bit-identical binaries on another build date/installation.

Compile the two small public clients, using the pinned pair explicitly:

```sh
a1_pair="$HOME/aros-sdk/hosted-x86_64/2026-12-22-d02e9b6ff6-gcc10.5"
rtk proxy bash "$HOME/aros-sdk/tools/disk-check.sh" "$PWD/.work/a1-codex" 10
rtk proxy "$a1_pair/bin/x86_64-aros-gcc" -O2 -fno-pic -fno-pie -Wa,-mrelax-relocations=no "$s/smoke.c" -o .work/a1-codex/stage-clients/C/A1Smoke
rtk proxy bash "$HOME/aros-sdk/tools/disk-check.sh" "$PWD/.work/a1-codex" 10
rtk proxy "$a1_pair/bin/x86_64-aros-gcc" -O2 -fno-pic -fno-pie -Wa,-mrelax-relocations=no "$s/public_related.c" -o .work/a1-codex/stage-clients/C/A1PublicRelated
```

## Run functional arms one at a time

Use new run IDs (below) because existing run directories/evidence must survive.
Commands are separate: **runner exit 1 is the actual normal hosted Shutdown**.
Read the preserved guest verdicts rather than stopping a command chain on that
status. Missing output, timeout, guest FAIL and inherited clipboard FAIL must
still be reported independently.

```sh
rtk proxy python3 "$s/run_hosted.py" probe-replay-baseline-512 --command C:A1Probe-v2-baseline
rtk proxy python3 "$s/run_hosted.py" probe-replay-baseline-768 --memory-mib 768 --command C:A1Probe-v2-baseline
rtk proxy python3 "$s/run_hosted.py" probe-replay-candidate-768 --arm candidate --memory-mib 768 --command C:A1Probe-v2-candidate
rtk proxy python3 "$s/run_hosted.py" contracts-replay-baseline-768 --memory-mib 768 --command C:A1Contracts-baseline
rtk proxy python3 "$s/run_hosted.py" contracts-replay-candidate-768 --arm candidate --memory-mib 768 --command C:A1Contracts-candidate
rtk proxy python3 "$s/run_hosted.py" reuse-replay-baseline-768 --memory-mib 768 --command 'C:A1Contracts-v2-baseline heap-reuse'
rtk proxy python3 "$s/run_hosted.py" reuse-replay-candidate-768 --arm candidate --memory-mib 768 --command 'C:A1Contracts-v2-candidate heap-reuse'
rtk proxy python3 "$s/run_hosted.py" smoke-replay-baseline-768 --memory-mib 768
rtk proxy python3 "$s/run_hosted.py" smoke-replay-candidate-768 --arm candidate --memory-mib 768
rtk proxy python3 "$s/run_hosted.py" public-related-replay-baseline-768 --memory-mib 768 --command C:A1PublicRelated
rtk proxy python3 "$s/run_hosted.py" public-related-replay-candidate-768 --arm candidate --memory-mib 768 --command C:A1PublicRelated
```

Expected bounded evidence: interpreter engine=0; phase/scaling PASS; 512 MiB
10-context safety skips; 768 MiB 1/2/5/10 contexts; six allocation conditions
five times; explicit markers, guest queries and free restoration; repeated
reuse PASS; parent/child shared value 11223344 and final lifetime count 1;
CPU result 2147450880; exact 256-byte file DATA; timer completion PASS.
The original integration controller reports FAIL because clipboard returns 20
in all five attempts and leaves signal warnings; preserve that negative result.
Public related calls show library open count 1/2/1. Actual addresses change
with host placement; classify every whole span anew. An unconstrained low result
is not a high-placement pass. Finite tests cannot promise the same future result.

The run worker mounts immutable pair/stage lower layers, adds its own upper,
sets interpreter mode and native provision, starts Xvfb automatically, boots,
captures logs/RSS, and unmounts. Namespaces kill descendants on worker exit.
Do not rebuild/change lower stages during a run. The worker is bounded to 150 s
for bootstrap and 180 s for containment; the external capture adds its own bound.
Native create failures and unresolved pending lifetimes must not be repaired
or ignored to make a comparison pass.

## Host-side tests

Run the central disk check first. To repeat the original invocation, omit the
regressions symlink and run make in the owned host build directory with the
source Makefile (`make -k -j1 -f "$SOURCE/developer/debug/test/m68kemu_host/Makefile" test`).
It took approximately 1,156 s here and failed due to tracing and five relative
recipes. The raw command includes all options. Four built core executables were
then run individually: test_m68kemu, test_moira_exec, test_hello_thunks, test_engine.

`retry_host.py` reads the preserved initial log, creates the relative-path
symlink, and reruns only those 39 failed targets. It took approximately 285 s
outside the tracing sandbox and passed. Keep leak checks enabled; do not call a
traced failure a code defect or claim the initial invocation passed. These
programs use host stubs and do not replace native AROS evidence.

## Collection, review and cleanup

`capture.py NAME --timeout SECONDS -- COMMAND ...` writes a unique command JSON.
It prefixes the actual command with `rtk proxy`. Reproduction invocations need
new capture names and a fresh campaign for new conclusions; the verdict generator
intentionally addresses this published campaign's frozen run IDs. Read the raw
schema before interpreting empty fields, timing phases or RSS.

Run source_audit.py and `git apply --check` for source facts/patch verification.
Verify tracked source remains unchanged (`git diff --exit-code`); host tests may
leave untracked Python caches. Original binaries/build trees stay out of git.
The approximately 2 GiB retained workspace is useful for independent review;
the registry identifies its owner/end condition. No full guest copy is retained.
After review, update the central registry under lock before deleting only this
owned campaign workspace, preserving committed logs/scripts/patches. Never
delete a qualified pair, another agent's tree or a shared resource as cleanup.

Stop after A1 publication/review. Paging, dynamic Fast RAM and production
changes require a separately agreed work order.
