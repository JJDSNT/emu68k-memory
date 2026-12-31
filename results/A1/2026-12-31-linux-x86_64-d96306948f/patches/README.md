# P1 experimental delta

Base: AROS `d96306948f915be86de7628784408d8e57e6074c`.
[Patch](p1-native-placement.patch): remove `MEMF_31BIT` from exactly the main
arena AllocMem call. Size, MEMF_CLEAR, native AllocMem accounting, guest
allocator/layout and engine are unchanged. Attribution remains with the AROS
Development Team; original m68kemu author Fabian Schmieder, later work including
Michele Dipace as documented upstream. This is independent research, not an
upstream proposal or commitment.

The patch is saved/reviewable, and [apply --check](../raw/035-patch-check.json)
passed. It was not applied to any user/upstream worktree. A generated private
source file compiled into one replacement object; all other emulator objects
were reused byte for byte. [Build evidence](../raw/025-build-candidate.json)
records their hashes and the linked outputs. No instrumentation edits to the
emulator were needed: native controllers include the unchanged private setup
function and link the same objects. Their separate entry path is a limitation.

To apply in a new disposable source checkout, use `git apply` with this patch.
The supplied builder instead derives the same one-line change and asserts that
the original allocation statement occurs exactly once. It never changes the
original checkout. Do not use this research patch as a qualified production fix.
