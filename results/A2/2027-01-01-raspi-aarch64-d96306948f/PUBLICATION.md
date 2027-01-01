# Native AArch64 A2 publication receipt

2027-01-01 UTC. Complete native evidence published in
31e0b5f84a266c164b496d36ec5346391f1c4ff9 with successful `git push origin main`.
Direct remote ref readback at22:48:56UTC returned that exact hash.
Experimental existing-control qualification was frozen in2ceebc2 before compile/
boot.33artifacts pass checksums; the manifest excludes itself and this receipt.

Native raspi3b/TCG1GiB,4CPUs visible:210ordinary allocation plus35independent
lifetime checks pass,0observed payload-cycle accounting drift. One actual boot;
no high placement, mapping, sparse reservation/backing, JIT or hardware claim.
Directory label d96306948f is source investigation; runtime provenance is the
older experimental control reported8ccf1f6826, exact correspondence unqualified.
No central SDK/image promotion or other-owner modifications. Existing original
image and prepared read-only base hashes are unchanged.

See [results](RESULTS.md), [reproduction](REPRODUCE.md), and
[combined review handoff](../REVIEW.md). Partial qualification is published for
independent review; no R2, production memory provider or upstream change.
