# Experimental deltas

No new emulator, native allocator, device, JIT or chipset patch was introduced
by A2. Placement comparisons reuse the unchanged A1 [one-line research delta](../../../A1/2026-12-31-linux-x86_64-d96306948f/patches/p1-native-placement.patch):
remove MEMF_31BIT from a still fixed-size, cleared, accounted arena request.
Baseline and candidate observers share the identical original controller
object and all other emulator objects. Build/run manifests retain hashes.

All other A2 changes are original research clients/fixtures, observers,
measurement/analysis orchestration and documentation under this campaign.
Clipboard correction cleans up the fixture's failure paths and records
operations; it does not repair the bridge. A1 evidence is preserved intact.
Upstream code remains attributed to its documented authors and keeps its
license; AROS m68kemu/Moira, m68kjit and Rigel are not A2 inventions.
