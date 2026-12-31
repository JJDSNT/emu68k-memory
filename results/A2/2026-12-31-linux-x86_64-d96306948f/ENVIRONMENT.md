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
