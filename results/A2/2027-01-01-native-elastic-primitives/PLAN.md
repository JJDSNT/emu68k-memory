# A2 extension: native elastic-memory prerequisites

2027-01-01 UTC. Owner explicitly resumed A2 after the native checkpoint
d1ca48a9956244dcaaad334d27ddb9b349c2be53. Preserve all earlier campaigns.
No R2, guest allocator/provider, kernel subsystem or upstream change.

Inventory existing native inputs before any build: owned PC d96306948f kernel,
SDK and prepared FAT volume; owned AArch64 control kernel/BSP/DTB, explicit
control SDK and prepared SD volume (reported8ccf1f6826, correspondence unqualified).
Reuse the same registered target workspaces, new `elastic-primitives` subdirs.
No new OS/toolchain build. Only bounded C observers and, if absent, one existing
PC m68kjit module target may be built incrementally in our own native build.
Earlier3600s build clock remains frozen; this newly authorized research phase
has a distinct600s compiler budget per target, max2jobs,10GiB whole workspace.
At most4new boots/target,300s each, one native VM at a time, same TCG/memory/board
configurations. No network/TAP/fixed ports; stop below1GiB host MemAvailable or
on central disk guard failure. Shared images/SDKs and prior evidence read-only.

## Preregistered experiments

1. Establish exact artifact hashes, native boot identity/CPU count, read-only
   address-width configuration where safely accessible, and matching public
   mapping/allocator contracts. Compare AArch648ccf1f6826 critical source blobs
   with d96306948f; this is source compatibility evidence, not binary provenance.
2. Compare ordinary64KiB AllocMem with MEMF_VIRTUAL64KiB: charge, clear/write/read,
   free/recovery. Request4GiB with MEMF_VIRTUAL|MEMF_NO_EXPUNGE only while total
   native RAM is demonstrably below4GiB; no clear/touch of any unexpectedly
   returned huge allocation. This tests that API/flag, not every conceivable
   virtual reservation. Never select an apparently unused address as owned.
3. On owned RAM only, establish actual identity map support. Allocate a24KiB
   window block and two12KiB donor blocks, selecting whole interior4KiB pages
   away from allocator metadata. Window ownership is physically charged; label
   it explicitly as a control, not sparse reservation. Map two distinct donor
   pages into adjacent window pages; verify bytes in both directions and across
   the page boundary. Record generic VirtualToPhysical's answer versus known
   donor identity. No DMA/device operation on aliases.
4. Unmap the second window page, never access the hole, verify the first live
   page and native pointer remain stable, then free the now-unaliased donor.
   Record counters before unmap, after unmap and after FreeMem separately.
   Reallocate/clear/reback that same window offset with a new marker, verify
   both live pages and cross-page view. Restore window identity mappings before
   freeing the window. If restoration fails, retain all still-referenced owned
   blocks, fail/stop that probe and terminate the isolated VM. No background
   tasks, asynchronous I/O or engine references may use released backing.
5. Pilot5cycles then30cycles/target, gate continuation on actual prior success.
   Record payload charge/release and retained metadata separately, including
   first-use map costs and repeat drift. Operation ticks are descriptive native
   ReadEClock observations, not performance noninferiority. Emulation does not
   qualify hardware timing/residency or arbitrary concurrent mapping races.
6. Independently run the existing upstream native m68kjitprobe where available,
   adapting output routing to serial only. Require actual translated counters,
   result bytes and lifecycle; NOHOST/fallback is not a JIT PASS. No sparse JIT
   provider or engine platform-gating override. PC m68kemu binary already exists;
   AArch64 m68kjit binary already exists; inventory before optional module build.

## Acceptance and stop

Each primitive has its own verdict. Associate/unmap/free/reback success does
not establish unbacked virtual ownership: the RAM window stays charged until
teardown.4GiB guest logical capacity is distinct from usable guest RAM; audit
ULONG exclusive limits, handle/MMIO/reserved ranges, interpreter base+offset,
JIT assumptions, endian bytes, native buffers and retained lifetimes.

Only proceed to a genuinely sparse common-window experiment if an existing
supported ownership contract is found. Do not invent a private global address
range allocator or modify page tables directly. If absent, publish that precise
AROS service gap, the measured primitives, architectural versus implementation
limits, and a comparative alternative matrix with required AROS/m68kemu changes.
Costs not measured stay hypothetical; include negative results, raw data,
reproduction, H1–H5, checksums and verified remote publication. Stop before R2
for owner evaluation.
