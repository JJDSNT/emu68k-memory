# Native environments and provenance

2027-01-01 UTC. [Inventory](raw/inventory.json) was recorded before any new
build. Reused existing Codex-owned native artifacts and registered workspaces;
no new OS/toolchain, central pair promotion or other owner's modifications.

| Input | x86_64 | AArch64 |
| --- | --- | --- |
| Runtime | AROS standalone PC SMP, QEMU8.2.2 TCG | AROS standalone raspi3b, QEMU8.2.2 TCG |
| Provision | i440fx8.2/max CPU,2 vCPUs,768 MiB;256 MiB below 4 GiB | board CPU defaults,4 CPUs visible,1 GiB |
| OS provenance | Own kernel/BSP/base/FS/legacy/shell d96306948f | Existing experimental ctl kernel/BSP/DTB, reported 8ccf1f6826; exact binary correspondence unqualified |
| Data volume | Owned snapshot of experimental PC FAT volume | Owned snapshot of experimental AArch64 SD volume |
| Compiler | Existing GCC10.5/binutils2.32 | Existing candidate GCC16.2/binutils2.47 |
| Explicit sysroot | Own native build Developer | Owned links to read-only original control Developer include/lib |
| JIT | Initially absent; only workbench-libs-m68kjit built from d96306948f in own existing build | Existing control library, hash7c4cbf5d…, reused |
| Observed VA configuration | CR4.LA57=0, active48-bit mode | EL1,TCR_EL1=0x0000000200803519,T0SZ25,39-bit VA,4 KiB granule |

Actual modules, compilers, SDK config, clients, libraries, volume and runner hashes
are in inventory, target-clients/volume JSONs and each boot manifest. PC's initial
native RAM counter total 804741169 bytes; AArch64's1000279888bytes. These are native
allocator totals, not host RSS; they are below each configured VM's provision.
The configured native VA modes exceed4GiB; they do not assign a private range to
a consumer or make the whole guest32-bit map usable RAM.

Critical AArch64 map/unmap/MMU/startup/boot and engine ABI source blobs at the
reported 8ccf1f6826 baseline are byte-identical to d96306948f:
[comparison](raw/aarch64-source-comparison.json). This allowed a scoped capability
experiment on the exact existing control without rebuilding it. It does not
prove full OS/SDK/binary provenance or qualify a central reference pair.
PC root filesystem libraries also retain mixed experimental provenance.

The source investigation, PC OS modules and newly built PC engine use full
revision d96306948f915be86de7628784408d8e57e6074c. Generic page allocator results
from the earlier native campaigns remain scoped prior evidence; this extension
uses ordinary accounted AllocMem backing and public map/unmap, not KrnAllocPages.
No hardware DMA, page-fault handling or per-process address-space implementation.

The new explicit600s compiler phase is separate from the frozen earlier native
build budget. Final preparations finish514.55s/520.69s after each phase's first
compile, including idle analysis time and snapshot preparation. Only C fixtures
and the missing PC JIT module were compiled. No old build clock was reset.
The PC module target also regenerates dependency makefiles/FDs and scans existing
source archives; its full bounded log remains raw/x86_64-jit-build.txt.

Four fresh COW boots per target; one native VM at a time, no network/TAP/fixed
ports. Stop on pipeline marker or300s. All eight reached the marker and were
terminated by the runner; SIGTERM is expected harness cleanup, not a guest
shutdown claim. Useful outputs retained within10GiB per workspace; see costs.json.
Both runtimes are little-endian emulation; big-endian and hardware qualification
remain unavailable. Endian-aware byte markers and the JIT's big-endian guest
fixtures do not establish general typed-structure interoperability.
