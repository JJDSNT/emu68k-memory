static BOOL table_empty(const void *page)
{
    const uint64_t *entries = page;
    for (unsigned i = 0; i < 512; ++i)
        if (__atomic_load_n(&entries[i], __ATOMIC_RELAXED) & 1)
            return FALSE;
    return TRUE;
}

static void detach_table(void *entry, APTR page, APTR *retired)
{
    __atomic_store_n((uint64_t *)entry, 0ULL, __ATOMIC_RELAXED);
    *retired = page;
}

/* Only the initially absent, guarded slot has the required donor provenance.
 * The private registry prevents other operations there until the shootdown.
 * No FreeMem or synchronous IPI while holding the native table lock.
 */
void a35_retire_tables(IPTR va, APTR retired[3])
{
    struct PML4E *root = __KernBootPrivate->MMU.mmu_PML4;
    struct PML4E *top = &root[A3_SLOT];

    core_PageTableLock();
    if (top->p) {
        struct PDPE *pdp = table_addr(top->base_low, top->base_high);
        struct PDPE *middle = &pdp[(va >> 30) & 511];
        if (middle->p) {
            struct PDE2M *pd = table_addr(middle->base_low, middle->base_high);
            struct PDE2M *leaf = &pd[(va >> 21) & 511];
            if (leaf->p && !leaf->ps) {
                struct PDE4K *desc = (struct PDE4K *)leaf;
                APTR pt = table_addr(desc->base_low, desc->base_high);
                if (table_empty(pt))
                    detach_table(leaf, pt, &retired[0]);
            }
            if (table_empty(pd))
                detach_table(middle, pd, &retired[1]);
        }
        if (table_empty(pdp))
            detach_table(top, pdp, &retired[2]);
    }
    core_PageTableUnlock();
}
