/* Private A3.5 probe. This embedded heap is never added to Exec's memory list. */
BOOL a35_fragmentation(IPTR *largest, IPTR *old_count, IPTR *new_count)
{
    const IPTR page = 4096, donor_size = 16 * page;
    const IPTR first_payload = HEADERS_SIZE - ROUNDUP(sizeof(hdr_t));
    APTR donor = AllocMem(donor_size, MEMF_PUBLIC | MEMF_CLEAR | MEMF_NO_EXPUNGE);
    if (!donor)
        return FALSE;

    struct MemHeaderExt *mhe = donor;
    krnCreateTLSFMemHeader("a35 isolated TLSF", 0, donor,
        ROUNDUP(sizeof(*mhe)) + TLSF_EMBED_MIN_SIZE, MEMF_PUBLIC);
    IPTR aligned = ((IPTR)donor + 4 * page - 1) & ~(page - 1);
    /* Two equal-class holes contain an aligned page. The third hole in
       the same class does not, and is inserted last to exercise list search. */
    tlsf_add_memory(mhe, (APTR)(aligned - first_payload), HEADERS_SIZE + page + 512);
    tlsf_add_memory(mhe, (APTR)(aligned + 3 * page - first_payload - 256), HEADERS_SIZE + page + 512);
    tlsf_add_memory(mhe, (APTR)(aligned + 6 * page - first_payload + 256), HEADERS_SIZE + page + 512);

    IPTR free = tlsf_avail(mhe, 0);
    *largest = tlsf_avail(mhe, MEMF_LARGEST);
    ULONG flags = MEMF_CLEAR | MEMF_HWALIGNED;
    BOOL ok = *largest == page + 512;
    APTR old = a34_aligned_page(mhe, &flags);
    *old_count = old != NULL;
    if (old)
        tlsf_freevec(mhe, old);
    ok = ok && !*old_count && tlsf_avail(mhe, 0) == free;

    *new_count = 0;
    for (unsigned i = 0; i < 128 && ok; ++i) {
        UBYTE *a = a35_aligned_page(mhe, flags);
        UBYTE *b = a35_aligned_page(mhe, flags);
        APTR c = a35_aligned_page(mhe, flags);
        ok = a && b && a != b && !c &&
             !(((IPTR)a | (IPTR)b) & (page - 1)) &&
             !a[0] && !a[page - 1] && !b[0] && !b[page - 1] &&
             tlsf_avail(mhe, 0) == free - 2 * page;
        if (ok) {
            a[0] = a[page - 1] = 0x35;
            b[0] = b[page - 1] = 0x53;
            *new_count += 2;
        }
        if (a) tlsf_freevec(mhe, a);
        if (b) tlsf_freevec(mhe, b);
        if (c) tlsf_freevec(mhe, c);
        ok = ok && tlsf_avail(mhe, 0) == free && tlsf_avail(mhe, MEMF_LARGEST) == *largest;
    }

    tlsf_destroy(mhe);
    FreeMem(donor, donor_size);
    return ok;
}
