# Native runtime configuration freeze

2027-01-01 UTC, before the first native boot. Separate from hosted semantics.
QEMU installed version8.2.2, pc-q35-8.2 machine, TCG thread=multi (no KVM),
CPUmax, two vCPUs, total768MiB. Its locally inspected q35 help exposes
max-ram-below-4g; configure256MiB below the boundary and the remaining512MiB
above4GiB, without increasing total VM memory. Native AROS PC_Memory source
describes separate low/31-bit and higher-priority high MemHeaders. Actual boot
memory map, allocations and whole arena spans must prove any high placement;
the configuration/request alone never counts as success.

Use one owned read-only boot ISO/stage at a time, no network adapter, monitor,
TAP, shared writable reference or fixed port. Serial debug is a file in the
owned run directory; no graphical interaction required for a passing probe.
Every QEMU run is bounded at300s. At most five qualification boots before
recording an environment blocker. First native boot must prove native kernel
and Exec/DOS/probe completion before any capability result is accepted.
Where a startup cannot reach the probe, classify boot as BLOCKED and retain
the whole serial log rather than substituting hosted execution.

Native capability output must be emitted after the measured allocation/free
critical section, preserving counter snapshots rather than charging log activity
to payload. Use native ReadEClock, record/calibrate actual frequency and zero/
backward increments; no hostlib clock or assumed hosted timing margin. Record
actual requested bytes separately from allocator charge/rounding. Unsupported
page-stat queries stayNA; never call uninitialized generic page allocation.

Only after that qualification, run the unchanged smpmmap test on its own
initially identity-mapped AllocMem memory. A passing owned mapping test is
neither a separate virtual reservation nor incremental newly allocated backing.
Retain page-table costs and full map/restore/cleanup status. A failed prerequisite
stops dependent tests. Native JIT/high-arena proof requires its actual active
engine and fixed arena comparison, independently of mapping qualification.

## Boot prerequisite refinement, before any native boot

The installed QEMU invocation manual documents multiboot kernels with multiple
comma-separated -initrd modules. Selected AROS bootstrap implements multiboot1.
Prefer this supported direct multiboot loader with the same native bootstrap,
kernel and package artifacts, plus an owned read-only ISO as the DOS volume.
This avoids building unnecessary GRUB tools. It does not use the Unix-hosted
AROS kernel or override engine gating. Actual native boot identity/probe
completion remain mandatory; failed attempts remain within the five-boot limit.

## Minimal standalone module set, before any native boot

The aggregate kernel target's USB package additionally builds Trident GUI,
whose catalog input is absent. Keep that failed aggregate build evidence.
The memory qualification boot instead uses original native kernel/BSP/legacy,
base and filesystem packages, plus original shell/shellcommands resources.
The native Exec/MMU/allocator code is unchanged. No USB/network peripheral is
needed for the owned CD volume, serial evidence and memory probes. Qualify only
this explicit minimal configuration; USB and the complete default image remain
unqualified. This target selection is not a fix or inference about mapping APIs.
