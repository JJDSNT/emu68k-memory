# Native x86_64 A2 publication receipt

2027-01-01 UTC. `git push origin main` published complete native evidence in
commit31e0b5f84a266c164b496d36ec5346391f1c4ff9.
At22:48:56UTC, direct `git ls-remote origin refs/heads/main` read back exactly
31e0b5f84a266c164b496d36ec5346391f1c4ff9 on JJDSNT/emu68k-memory.

Prerequisite/native plans22bd876, minimal runtime freeze d08f82b, corrected
existing-image fixture preregistration1cdccfd precede native measurements.
This exact campaign contains92checksummed artifacts, including original build
failures, incomplete first boot, complete second boot, original observer and
upstream smpmmap results, analyzers, CSVs, source references and costs.
Checksums exclude themselves and this later publication receipt.

210ordinary allocations plus35independent lifetime checks pass;105ANY spans
actually above4GiB. smpmmap on2CPUs:12800worker maps,0errors, final2PASS/0FAIL/
0INVALID. Generic page-size query unavailable, page budget/residency and mapping
accounting costsNA. Separate virtual ownership/backing/reclaim remain unqualified.
Kernel modules are pinned d96306948f; reused experimental FAT libraries retain
explicit provenance limits. QEMU TCG is not hardware performance qualification;
300s timeout after completion leaves guest shutdown unqualified.

Preservation audit verifies128A1 and489frozen hosted A2 files plus unchanged
original native volumes. Both native workspaces are locally registered closed,
no active VM, useful artifacts retained within their budgets. Review
[combined handoff](../REVIEW.md); stop before R2, production/upstream changes
or central pair promotion.
