# A2 native elastic-primitives publication receipt

2027-01-01 UTC. Published on JJDSNT/emu68k-memory main:

- Preregistration/inventory:bc40b8f1202e200563d2a6cfc5586f57c8c71e65.
- Primary evidence/replication freeze:a1c5ce03bcc1f5eee53429b5a70f620434058a8a.
- Distinct physical replacement freeze:1341712eca4815c2b10a6b434b3122a4726b8476.
- Complete results/matrix/audit:0c92eea12d28ca01a6d6b4a36688044496f91ab2.
- Final timing-field clarification/checksums:248a8634c14d06999175637ecdcd82570f59193a.

git push origin main succeeded. Direct git ls-remote origin refs/heads/main
read back exactly248a8634c14d06999175637ecdcd82570f59193a. This receipt follows
that verified publication and is excluded, with the manifest itself, from the
92artifact checksummed set to avoid self-reference.

Eight actual standalone QEMU TCG boots: four per target.280native alias/unmap/
free/reback cycles,70forced distinct physical replacements with old-page reuse
witness,184native JIT checks, all scoped positive tests PASS. Negative findings
remain visible: MEMF_VIRTUAL charges RAM and cannot reserve4GiB in this path;
unmap alone releases0backing bytes;8KiB first-use table allocation retained in
each boot; generic virtual-to-physical returns the alias rather than its donor.
No real unbacked4GiB window, sparse guest provider or full m68kemu integration.

The [preservation audit](raw/preservation-audit.json) verifies742previously
checksummed artifacts, original A1 tree identity, unchanged earlier native and
hosted reports, original native images and prior/prepared bases. Both owned
native workspaces are registered closed; no running VM, four-boot bounds reached,
no more compilation or experiments in this bounded phase.

Review [results](RESULTS.md), [precise missing capabilities](MISSING-CAPABILITIES.md),
[alternative matrix](DESIGN-COMPARISON.md) and [reproduction](REPRODUCE.md).
Architecture versus AROS service gaps, limited AArch64 binary provenance,
interpreter/JIT/interop obligations and measured/conditional costs are explicit.
No OS/toolchain rebuild, central promotion, upstream change, production memory
provider or R2 implementation. Stop for the owner's evaluation.
