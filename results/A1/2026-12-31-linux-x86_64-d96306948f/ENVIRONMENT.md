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
