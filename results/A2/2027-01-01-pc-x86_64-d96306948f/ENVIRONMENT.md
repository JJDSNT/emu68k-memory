# Standalone x86_64 environment freeze

2027-01-01 UTC, before configuration/build/boot/probe. Primary native target;
the prior hosted environment is not equivalent for memory qualification.

Selected source/OS/module d96306948f915be86de7628784408d8e57e6074c;
existing read-only A1 snapshot and Moira revision in PLAN. Recheck source diff
and exact input hashes. Existing central active hosted-x86_64 pair is
2026-12-22-d02e9b6ff6-gcc10.5, whose compiler matches selected x86_64 default.
Reuse its compiler only; native OS objects/configuration must come from the
selected source. No qualified pc-x86_64 pair/current was found. Another agent's
pc SMP build exists in the registry but will neither be used nor changed.

QEMU x86_64 and AArch64, xorriso and nasm are installed. Host grub-mkrescue is
absent; inspect the source-supported boot prerequisites, including its own boot
targets. /dev/kvm is absent, so any boot is QEMU TCG, not hardware/KVM evidence.
No package install or reference promotion is included. Host is Linux WSL2 x64;
actual tool versions, disk, memory, compiler artifacts and configuration will
be retained in discovery. Use central ports-sources only as read-only source
cache, with new build/generated outputs exclusively in the owned workspace.

No native result is claimed by this freeze. Source presence is not proof that
generic page allocation is initialized or works with the selected TLSF native
allocator; hardware mapping and budgeted backing are distinct prerequisites.

## Appended preparation evidence

001 records compiler/source hashes, target defaults, central registry and tool
versions. 002 failed because source configure tries to generate x86_64-aros-uname
inside the selected toolchain prefix, which was protected read-only. The pair
was not modified. 003 configures successfully using an owned prefix containing
links to the identical immutable compiler/lib/include inputs, with only the
build-generated uname local. Native configuration selects pc-x86_64 SMP,
USE_MMU=yes, GCC10.5.0/binutils2.32 and serial debug port1. This is configuration
evidence, not a standalone boot or memory measurement.

004 initially lacked the shared UnicodeData input; 005 records its existing
read-only cache identity. 006 exposed concurrent MetaMake makefile-generation
collision when two top-level targets ran together. Subsequent top-level targets
are sequential, with at most two internal compiler jobs. 007 needed an archive
in a cache subdirectory rather than the initially linked flat archive set; 008
records the complete existing archive input links. All generated files/downloads
remain in the owned workspace; no compiler rebuild or reference promotion.
Original failures and full persistent build logs are retained. No runtime
qualification follows from resolving a preparation failure.

## Actual runtime and corrected image availability

See EXISTING-IMAGES.md and RUNTIME-PLAN.md amendments: existing experimental
PC/AArch64 images were available outside the central qualified-pair inventory.
The PC fixture reuses only an owned snapshot of the existing FAT volume, with
our own pinned native kernel modules and probe binaries. The initial assertion
above that another agent's image would not be used describes the first plan;
the explicit pre-measurement amendment supersedes it without changing originals.
Filesystem libraries have mixed/unqualified provenance. The complete default
image, USB, C++ runtime and central pair remain unqualified.

Actual successful boot: i440fx8.2, TCG multi-thread, max CPU,2vCPUs,768MiB,
max-ram-below-4g256MiB, IDE qcow2 overlay, debug=serial, no network. Native boot
reports64-bit SMP compiled Jan1,2027; probe sees2CPUs. Hardware/KVM and hosted
memory semantics are not substituted. The VM hits its300s bound after complete
probe/mapping output; guest poweroff is not established. Two native boots total.
