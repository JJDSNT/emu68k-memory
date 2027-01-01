# A2 environment freeze

2026-12-31 UTC. Research work order at `9e07557cc61132d8f1455d802b34540dfa8b0108`.
Selected module/source, Moira and read-only image/SDK are the exact A1 inputs
listed in PLAN. Reuse does not silently qualify the entire mixed revision
system: observations remain scoped to that configuration.

Initial discovery: qualified central hosted x86_64 pair exists at
`2026-12-22-d02e9b6ff6-gcc10.5`, GCC 10.5.0/binutils 2.32. Qualified amiga-m68k
pair exists, but is not one of A2's 64-bit host targets. AArch64 Raspberry Pi
candidate `2026-12-24-8ccf1f6826-gcc16.2` explicitly says unqualified, not current,
and has no qualified reference guest. No central standalone x86_64 or hosted
AArch64 pair was found. Do not use other agents' builds as qualified substitutes.

Host remains Linux x86_64 under WSL2 (Intel i7-8550U, eight logical CPUs,
little endian); refresh exact OS/resource/tool/input hashes in raw discovery.
Initial central disk check passed. No native A2 result has yet been collected.

Owned new workspace to register: `$RESEARCH/.work/a2-codex` for original native
controllers, immutable/content-identified stages and writable run uppers.
Existing registered A1 workspace is a read-only input, never an A2 output.
Its published evidence subtree is frozen by Git tree and checksums. Central
pair and reference images remain read-only. No shared TAP/fixed port.

Native RAM provision planned 805,306,368 bytes, as matched A1 configuration.
Engine interpreter, no external chipset. Keep original graphics limitation
visible. Calibrate native clocks before claiming resolution/performance.
All published command logs redact literal home paths; no environment/secret
dump. Actual build/run identities and any amendments will be appended with
raw links rather than retroactively changing this freeze.

## Observed execution record (appended after preregistration)

Discovery [001](raw/001-inventory.json) verifies the original selected source
is unmodified, all reused A1 objects match their recorded hashes, and `current`
still resolves to the frozen qualified pair. All audited native capability,
timer and clipboard-service source blobs match between selected source and
image revisions; m68kemu_devices.c differs, deliberately supplied by the frozen
d96306948f module/linked observers in both arms. This is not a new image build
or a claim that every API in the mixed revision system is qualified.

The new workspace was registered under the central lock, preserving the A1
row and all other owners. Only original client objects and explicit 68000
fixtures were built. No central pair, reference image, other project or shared
host resource was altered. Disk floors were checked before each build/run.
Each actual run provisions 512 MiB low +256 MiB high native RAM; native ANY
and 31BIT counters overlap. No network/TAP/fixed port; one contained process,
mount and user namespace and automatic Xvfb display per boot.

All probes execute through the known graphics/emergency-shell fallback.
Interpreter engine is Moira0, no external chipset. The native capability
client does not invoke an emulator. Actual runtime clock: supported hostlib
libc CLOCK_MONOTONIC, Linux x86_64 timespec with two signed64-bit fields;
nominal 1 ns, observed positive increments ~100ns, zero backward calibration
reads. AROS EClock remains200Hz and GetUpTime is tick-coarse here. Host page
size4096; unsupported AROS page statistics are NA, not inferred from it.

Existing JIT source gates real execution to standalone builds. No selected
qualified standalone x86_64 or hosted AArch64 runtime was found. The available
Raspberry Pi AArch64 SDK explicitly remains unqualified and has no qualified
reference guest. Read-only chipset project HEAD 8a05edc7cc59be0d5bb3678805cc15bef9fc3e2e
does not provide the matching selected Kaffeine reference/source/runtime
contract; its documented AROS/Rigel inputs cannot be silently substituted.
No engine gating override, borrowed other-agent build or infrastructure build
was attempted. Native MMU sources are source evidence only. Big-endian host
and representative licensed real-application workloads are unavailable here.

Manifests record actual stage/input/module/kernel/bootstrap/runner hashes,
runtime provision and command for each boot. They distinguish the allocation
policy module and actual arena span. The definitive timing series uses one
unchanged content-identified stage and runner with RSS disabled. Separate
demand/clipboard boots enable sampled RSS with explicit PID/PPID/process role.
No per-context physical-resident metric was obtained. Negative transport
attempts and fixture cleanup are recorded in [raw schema](raw/README.md),
not hidden as successful OS-exit observations.
