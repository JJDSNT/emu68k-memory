# Existing native AArch64 control: bounded exploratory qualification

2027-01-01 UTC, before compilation or measurement. This amends the original
no-other-agent-image restriction to allow read-only experimental inputs copied
to our registered workspace, following the owner's correction about existing
native images. No original is modified or booted writable.

Source investigation remains d96306948f. The existing native control binary
set is `$HOME/aros-crt/.work/a64/ctl`: kernel, BSP and Raspberry Pi3 DTB.
The preparation recipe `aros-crt/.work/q/a64ctl.sh` reports producing it from
the native candidate build after reversing three experimental part1 patches.
The registry identifies that build's baseline8ccf1f6826. This is reported
provenance, not proof of an exact unmodified source-to-binary correspondence.
Freeze all hashes before boot. Do not relabel the image as d96306948f or as a
qualified central pair. Findings qualify only this exact experimental instance.

Use existing GCC16.2/binutils2.47 read-only with an explicit owned sysroot
whose include/lib links select the existing control Developer headers/static
libraries, also read-only and hashed. Compile only the original bounded C
ordinary-allocator observer adapted to identify this target and provenance.
Do not build an OS/toolchain or use the other owner's current experimental SDK.
No C++ or m68k interpreter/JIT placement claim follows.

The SD volume `aros-crt/.work/a64/card.img` is copied once into our workspace;
inject only our observer and startup into that owned copy, then freeze it.
Each run uses a qcow2 writable overlay on the owned read-only base.
QEMU8.2.2 raspi3b, native CPU defaults,1GiB, TCG, no network, no fixed port,
serial0 null and serial1 to an owned log as the existing native recipe specifies.
Only one native VM runs at a time. At most5boots, each300s; total workspace10GiB;
compiler phase at most3600s, at most2jobs, disk/memory guard before tests.

Run five ordinary-allocator pilot cycles for six ANY/31BIT size conditions and
independent lifetimes, followed by30cycles only on a successful pilot. Calibrate
native ReadEClock. Require actual native boot/probe completion and byte/accounting
checks. Above4GiB placement is not expected from this1GiB board and is not a gate.
No performance comparison across targets or equivalence of hosted/native memory.

KrnStatMemoryA page-size-only may be observed; no generic page allocation or
page-budget traversal without established allocator compatibility. Mapping,
common-window reservation and incremental backing remain NOT RUN because exact
kernel provenance and supported ownership/reclamation prerequisites are not
established here. A passing ordinary C test does not qualify those contracts.
Preserve all failures. Stop on the documented ownership gate; publish separately
from the pinned native x86_64 results and before independent review/R2.
