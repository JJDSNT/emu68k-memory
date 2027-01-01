# Standalone AArch64 environment freeze

2027-01-01 UTC, before configuration/build/runtime. Intended source/OS/module
d96306948f915be86de7628784408d8e57e6074c, original and unmodified. The existing
raspi-aarch64 compiler candidate was produced from8ccf1f68268d68287c432f438a67c98fde200d74
with GCC16.2/binutils2.47, but has no pair.json/current/reference guest and is
not a qualified runtime. Record its suitability/limitations rather than treating
it as equivalent to an available native system. QEMU system AArch64 exists;
exact board/boot support must be checked. No big-endian qualification follows.

Other agents own central AArch64 source/build work; they remain untouched.
No native AArch64 measurement or runtime equivalence is claimed. New evidence
will distinguish source facts, compiler/build results and actual native boots.

## Existing control amendment and actual boot

The initial freeze above describes intended d96306948f runtime qualification.
Subsequent inventory found existing experimental native images. RUNTIME-PLAN.md
explicitly freezes an exploratory control before compilation/measurement:
reported baseline8ccf1f6826, exact source-to-binary correspondence unqualified.
Directory source label remains the source investigation; no runtime d963 claim.
Own snapshots of ctl kernel/BSP/DTB and card.img, exact hashes in raw003,
read-only existing control Developer include/lib, explicit owned sysroot,
GCC16.2/binutils2.47, no OS/toolchain build or other owner's modifications.
QEMU8.2.2 raspi3b TCG1GiB,4CPUs visible, one native boot, no network/fixed ports.
Native C observers complete pilot5/repeat30; ownership/map/JIT gates remain open.
Little-endian emulation does not qualify big-endian execution or real hardware.
