# Environment freeze

Initial discovery: 2026-12-31 UTC. Experimental target is x86_64 Unix-hosted
AROS, Moira, no JIT, no external chipset. These are intended configuration
values until a successful build/run confirms them.

- Selected AROS source: `d96306948f915be86de7628784408d8e57e6074c`.
- Research baseline: `cfb30be` (clean `main`).
- Central hosted pair: `2026-12-22-d02e9b6ff6-gcc10.5`; its manifest states
  AROS `d02e9b6ff6995d89244e7621ce4c677b41a05307`, GCC 10.5.0,
  binutils 2.32. Reference image and SDK remain read-only.
- Host: Linux `6.18.58.1-microsoft-standard-WSL2`, x86_64 little endian,
  Intel Core i7-8550U, eight logical CPUs. Initial `/proc/meminfo` reports
  MemTotal 12,164,756 KiB and swap 3,145,728 KiB. These are host values, not
  AROS provision or guest usable RAM.
- Initial storage gate: central `disk-check.sh` returned 0. Linux filesystem
  had approximately 536 GB available; exact subsequent capture is authoritative.
- Owned workspace to register: `$RESEARCH/.work/a1-codex`; source/build/run
  layers under it. Other agents' trees are inspected read-only only.
- Actual arena placement, AROS memory provision, runtime counters, workload
  outcomes and build identity: not yet measured.

Capture commands, tool versions, hashes, configure invocation and changes to
this freeze will be appended with raw evidence links. Public paths use
`$RESEARCH`, `$SDK`, `$SOURCE`, `$BUILD`, `$PAIR` or `$HOME`; personal names,
private paths and environment values unrelated to the experiment are omitted.
Published command output will explicitly state deterministic path redactions.

## Actual frozen configuration and provenance

The selected source built successfully: no fallback source revision was used.
Moira submodule: `1efd69467ca13b27b2fb40febd5cb31dbecdea5f`. Its upstream
repository is Dirk W. Hoffmann's Moira; other submodules were not required.
Only disposable source/build/run directories in the registered campaign
workspace were written. Local partial-object setup failures and the interrupted
checkout are retained in raw attempts 001, 003, 006, 007, 011; complete snapshot
fetch/restore succeeded in 012/013. No other source repository was changed.

[Environment capture](raw/014-environment.json) includes compiler versions,
host counters, pair manifest and artifact hashes. [Source audit](raw/034-source-audit.json)
compares relevant module, allocator and bootstrap files against the image source.
The full image's compatibility is not inferred from that subset.

- SDK C/C++ drivers: GCC 10.5.0, binutils 2.32, qualified pair above.
- Host C/C++ compilers: Ubuntu GCC 13.3.0; Python 3.12.3.
- Build: direct SDK module build, **no AROS configure invocation or new OS
  build**. Selected revision's genmodule/file list; O2, no PIC/PIE,
  `-Wa,-mrelax-relocations=no`, GNU C11/C++20, no narrowing warnings for Moira;
  static runtime libraries. [Exact commands](raw/017-build-baseline.json).
- Baseline module SHA-256:
  `2dd4d39ba332f097c0f552932e64ec19d72e7302b85f2352b480c649760c3a0a`;
  12,394,560 bytes. Candidate/individual controller/object hashes are in
  [025](raw/025-build-candidate.json), [027](raw/027-build-contracts.json)
  and each run's manifest. Original OS m68kemu.library was covered by the
  experiment's read-only lower layer, never edited in the reference image.
- Native AROS provision: 536,870,912 bytes for initial pilot; 805,306,368 bytes
  for matched P1 runs (536,870,912 low plus 268,435,456 additional native RAM).
  Actual spans are recorded in every boot log. Guest arena remains 33,554,432.
- Runtime selection: `M68KEMU_CPU=interpreter`; no external chipset provider.
  Internal controllers v2 initially rely on the default interpreter; their
  observed `engine=0` is logged. Integration controller explicitly selects
  the interpreter through the existing engine-selection function.
- Isolated mount/PID/user namespaces, overlayfs over the qualified image and
  stage, Xvfb with an automatically selected display. No shared TAP/fixed port.
  Graphics initialization failed; actual execution is genuine AROS emergency
  shell with Exec, DOS and timer services. Shutdown exit 1 is normal, as confirmed
  against the identical bootstrap source at both revisions.
- Timer: timer.device ReadEClock, observed 200 Hz; 5,000,000 ns tick. Host
  measurement clocks use Python monotonic_ns. No CPU affinity/frequency lock.
- Linux host MemTotal initially 12,456,710,144 bytes, swap 3,221,225,472 bytes;
  these are not native AROS or guest capacities. Relevant environment only was
  captured; no credentials or unrestricted environment dump was published.
- Storage stayed below the 10 GiB campaign budget (approximately 2 GiB during
  execution); central floors were not lowered. Overlayfs leaves a mode-000
  empty work subdirectory; early disk checks emitted traversal warnings.
  The owned directories were made readable, and later checks passed. The
  warning was not a capacity failure; no reference image was copied per run.

The host suite overlapped exploratory runtime pilots. This can affect timings
and host noise; no definitive performance comparison uses those timings.
Native pool counters are inside AROS and are not the Linux allocator counters.
Repeated workloads within one boot are not independent boot repetitions.

Public raw evidence replaces literal home-directory prefixes with `$HOME`.
Raw command capture otherwise preserves stdout/stderr and exit status, including
fixture failures and nonzero normal shutdowns. Run manifests identify immutable
lower layers. Builds/binaries/writable upper layers remain local and are not
published; all original fixture sources and reconstruction commands are included.

[Closing checks](raw/044-final-state.json) confirm unchanged selected qualified
inputs, no tracked source edits, passing storage gate, 2,281,648,128 bytes of
workspace storage reported by du, and no AROSBootstrap process in the observing
namespace. [Legacy](raw/042-reconstruct-legacy-controller.json) and
[current](raw/043-reconstruct-current-controller.json) controller reconstruction
both compiled/linked successfully. They are reproduction checks, not additional
runtime observations; original recorded binary hashes remain authoritative.
