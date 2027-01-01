# Fourth boot: different physical backing at the same virtual offset

2027-01-01 UTC, before replacement compilation/measurement. Primary and both
replicas reused the same physical donor after FreeMem/reallocation in all105
cycles/target. Preserve them. The fourth and final permitted boot independently
runs pilot5/repeat30 with the following diagnostic refinement, not a replacement
of earlier data or R2 provider.

After unmapping/freeing B, allocate a12KiB witness block that reuses its former
physical page and keep it live. Then allocate a different12KiB donor B2, map B2
at the same window offset, verify new bytes and the unchanged live A pointer,
and verify writing the remapped window does not alter the witness. Require
old-B/witness identity and distinct B2; otherwise fail the diagnostic rather
than claiming physical replacement. No access to the hole, no external retained
reference, restore identity before freeing all blocks. Peak owned payload control
increases from48KiB to60KiB; window remains physically charged24KiB.

Use separate observer binary, frozen volume and run ID replacement. Preserve
original prepared bases/probes and logs. Existing native kernels unchanged;
compile only this C observer within the existing new-phase600s budget, no clock
reset. Same four-boot ceiling,300s bound and guarded isolated COW boot. JIT probe
remains the same independent fully backed-memory test, not sparse JIT execution.
