# Replication freeze after the primary boots

2027-01-01 UTC, before either replica boot. Both primary native instances
completed pilot5/repeat30 nonidentity mapping/reclaim cycles and23native JIT
checks. Both retained8192bytes at first identity-window split, then0bytes
additional per-cycle drift. The generic virtual-to-physical call returned the
window address rather than the donor. These original observations remain fixed.

Run exactly two additional independent boots per target, named replica1 and
replica2, using the same read-only prepared base/client/library/kernel hashes,
fresh qcow2 overlays, same boards/CPUs/RAM/TCG. Each repeats pilot5/repeat30 and
the same JIT fixture. No new compilation, protocol/threshold change, replacement
of failed runs or timing significance claim. This stays within the original
four-boot ceiling and tests whether first-use retained cost and payload recovery
repeat across kernel restarts rather than only within one warm allocator.

Accept each row independently and retain all failures; a complete pipeline
marker is only transport completion. Stop dependent work on a failed pilot.
Report actual counts, per-boot first-use cost, later drift, actual native spans,
JIT counters and native VA configuration. Three boots are finite qualification,
not hardware, exhaustive SMP, sparse reservation or full4GiB guest support.
