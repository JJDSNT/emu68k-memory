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
