# AArch64 contribution to architectural comparison

The exact experimental native instance charges and releases ordinary allocator
payload while preserving clear/live bytes and separate allocation lifetimes.
It does not qualify separate virtual reservation, page-backed accounting or
mapping reclamation. Thus it supports retaining ordinary allocation as a known
primitive; it cannot choose a sparse provider or claim parity with native PC.

The native-first [comparison](../2027-01-01-pc-x86_64-d96306948f/DESIGN-COMPARISON.md)
compares the fixed arena, smaller configurable arena, stable sparse view and
segmented/hybrid alternative. Every ownership, cross-segment span, lifetime,
JIT/metadata and cost assumption remains target-specific. Chip RAM and guest
reserved ranges remain fixed compatibility contracts.32-bit guest addresses do
not imply4GiB usable RAM; this native board has1GiB configured physical RAM.

No measured native guest savings, residency or copy reduction. A smaller arena
is the simplest ordinary-allocation baseline to compare after representative
native demand is measured. A sparse view remains a hypothesis until an owned
range and accounted backing/reclaim contract are established. Stop before R2;
first qualify source/SDK/runtime correspondence and an owned mapping test.
