# Reproduction and prerequisites

Start from this repository's AGENTS.md and the central SDK POLICY/WORKFLOW
and locked workspace registry. Use a new owned checkout/workspace, one VM
at a time, never another agent's tree. Published A1/A2 raw files are immutable;
capture.py and run_hosted.py refuse reused run IDs. Preregister a new campaign
directory for new measurements. Analysis below only rewrites derived A2 tables.
Never run A1 analysis/generators against the published original evidence.

## Review without AROS

From repository root, Python 3.12 and RTK suffice for retained-data analysis:

```sh
s=results/A2/2026-12-31-linux-x86_64-d96306948f/scripts
rtk proxy python3 "$s/analyze.py"
rtk proxy python3 "$s/verdicts.py"
rtk proxy python3 "$s/verify.py"
```

The paired analysis must find 60 complete timing boots, 540 context rows,
30 paired boot statistics per workload/phase and the frozen margins. It uses
10,000 paired bootstrap samples, seed 20261231 separately per endpoint and
empirical nearest-rank 2.5%/97.5% percentiles. Effect is geometric mean of
paired candidate/baseline median ratios. No failed/missing run is replaced.
CSV observations preserve per-run units and actual base/end. Checksums cover
original logs, scripts and reports; verify.py checks those read-only.

## Exact native inputs

The measured setup is Linux x86_64/WSL2, the qualified central
`hosted-x86_64/2026-12-22-d02e9b6ff6-gcc10.5` pair, OS/SDK d02e9b6ff6,
GCC 10.5/binutils 2.32, source module d96306948f and Moira 1efd69467c.
Full revisions/hashes are in PLAN, ENVIRONMENT and raw/001. The pair/image
are not redistributed here. Missing coherent SDK/image is a prerequisite,
not permission to rebuild/promote an unrelated target. No independent-host
restore qualification or universal bit-identical build claim is made.

Runtime dependencies: RTK, Python, git, setpriv, unprivileged user/mount/PID
namespaces, overlayfs, Xvfb/xauth. No TAP, network service or fixed port is
required. The native observers use the supported hostlib clock symbol and
explicit Linux x86_64 timespec ABI only for measurement. Changing OS/ABI
requires separate calibration/design. No Linux memory analogue is used.

The actual A2 run reused only frozen A1 emulator objects/source/modules,
hash-checked in raw/001; it did not build a full toolchain or touch A1 inputs.
For a fresh disposable restore, reconstruct the A1 module/object inputs using
[A1 reconstruction](../../A1/2026-12-31-linux-x86_64-d96306948f/REPRODUCE.md)
in that new checkout, up through build_module/build_candidate only, and retain
upstream licenses. Do not overwrite the original campaign. Qualify equivalent
semantics if embedded paths/dates cause rebuilt binary hashes to differ.
The candidate removes only MEMF_31BIT from the fixed arena allocation;
the exact [A1 patch](../../A1/2026-12-31-linux-x86_64-d96306948f/patches/p1-native-placement.patch)
and all unchanged objects remain the baseline contract.

## Build only original observers and guests

Register the A2 workspace under the central lock (register.py changes only
this checkout's row, no commit to the central SDK repository). Confirm current
is the pinned version. The recorded central disk check passes before every
build/run; budget is 2 GiB new workspace and 768 MiB per isolated guest.

```sh
rtk proxy python3 "$s/register.py"
rtk proxy mkdir -p .work/a2-codex/build .work/a2-codex/stage/C .work/a2-codex/stage/Fixtures
rtk proxy python3 "$s/build.py" capability
rtk proxy python3 "$s/make_timing_guests.py"
rtk proxy python3 "$s/build.py" timing
rtk proxy python3 "$s/make_clipboard_guests.py"
rtk proxy python3 "$s/build.py" clipboard
rtk proxy python3 "$s/make_demand_guests.py"
rtk proxy python3 "$s/build.py" demand
```

Each comparison links one identical observer object against unchanged frozen
emulator objects; candidate substitutes only the A1 memory-policy object.
Observers include the original setup code, not a replacement engine or mock.
Fixtures are original explicit big-endian 68000/HUNK programs. New original
code license/provenance is in scripts/LICENSE.txt and INTEGRATION.md.

## Execute a newly preregistered campaign

Use new IDs; the following example IDs intentionally differ from originals:

```sh
rtk proxy python3 "$s/capture.py" review-capability --timeout 220 -- python3 "$s/run_hosted.py" review-capability --command 'C:A2capability 30'
rtk proxy python3 "$s/capture.py" review-clipboard-baseline --timeout 220 -- python3 "$s/run_hosted.py" review-clipboard-baseline --command C:A2clipboard-baseline
rtk proxy python3 "$s/capture.py" review-clipboard-candidate --timeout 220 -- python3 "$s/run_hosted.py" review-clipboard-candidate --arm candidate --command C:A2clipboard-candidate
rtk proxy python3 "$s/capture.py" review-demand-baseline --timeout 220 -- python3 "$s/run_hosted.py" review-demand-baseline --command C:A2demand-baseline
rtk proxy python3 "$s/capture.py" review-demand-candidate --timeout 220 -- python3 "$s/run_hosted.py" review-demand-candidate --arm candidate --command C:A2demand-candidate
```

Run five baseline-only pilot boots before freezing any new numerical timing
amendment. The actual amendment here is TIMING-PLAN.md committed cf97944 before
the first candidate timing. After its prerequisites, timing_series.py executes
the 30 deterministic AB/BA pairs with RSS disabled; in a new campaign adjust
its IDs/output campaign path rather than overwrite these original logs.
Do not compile/change workloads or run another VM during the definitive series.

Bootstrap exit 0 or 1 can accompany completed Shutdown in this environment;
the runner preserves it and reads scientific markers independently. Marker
presence alone is not PASS: inspect function/byte/counter verdicts. The
clipboard controller deliberately completes and reports guest failures without
aborting independent work. Original runner errors and cleanup correction are
documented in raw/README.md. Current runner retries normal unmount briefly;
the process/mount namespace bounds resources even if cleanup fails.

The guest boots through the known graphics/emergency-shell limitation. Exec,
DOS, timer and interpreter are real, but this does not qualify graphics,
standalone JIT, chipset, AArch64 or other ABI/platforms. Native reservation
progression stops when CAPABILITIES documents the missing contract; no hidden
mmap fallback, unmapped access or allocator implementation is needed.

After a new execution, retain all outcomes, derive tables, verify input/A1
preservation and mark only the owned workspace closed with register.py --closed.
Review changes locally before publishing only this research repository.
