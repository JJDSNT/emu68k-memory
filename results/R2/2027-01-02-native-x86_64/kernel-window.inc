/* R2 private native PC range adapter over A3.5. All callers hold registry_busy.
 * Only exact live ranges occupy this band. Placement spreads initial bases
 * across guest-width boundaries to leave adjacency available.
 */
#define R2_START (A3_BASE + (256UL << 30))
#define R2_STRIDE (1UL << 32)

struct R2Mapping {
    struct R2Mapping *next;
    IPTR owner, base, size;
    APTR raw;
    IPTR bytes;
};
static struct R2Mapping *r2_mappings;

static IPTR r2_adjacent(IPTR addr)
{
    IPTR limit = A3_LIMIT;
    for (struct R2Mapping *r = r2_mappings; r; r = r->next) {
        if (addr >= r->base && addr < r->base + r->size)
            return 0;
        if (r->base >= addr && r->base < limit)
            limit = r->base;
    }
    return limit - addr;
}

static int r2_unmap(IPTR base, IPTR size, struct KernelBase *KB)
{
    IPTR end = base + size;
    while (base < end) {
        IPTR next = (base + MAP_2M_SIZE) & ~(IPTR)MAP_2M_MASK;
        if (next > end) next = end;
        /* A3.5 retires one path. Each call stays in one leaf-table span. */
        if (!a3_private_unmap((APTR)base, next - base, KB, TRUE))
            return FALSE;
        base = next;
    }
    return TRUE;
}

/* 7: create or append one donor, 8: release a donor, 9: adjacent VA.
 * The owner cookie identifies a space, so a related guest Task may use it.
 */
static int r2_window(struct A3Request *req, struct KernelBase *KB)
{
    IPTR base = req->base, size = req->size, owner = req->offset;
    if (!owner)
        return A3_BAD;
    if (req->op == 8) {
        struct R2Mapping **link = &r2_mappings;
        while (*link && ((*link)->base != base || (*link)->owner != owner))
            link = &(*link)->next;
        struct R2Mapping *r = *link;
        if (!r || r->size != size)
            return A3_BAD;
        if (!r2_unmap(r->base, r->size, KB))
            return A3_MMU;
        *link = r->next;
        FreeMem(r->raw, r->bytes);
        FreeMem(r, sizeof(*r));
        return A3_OK;
    }
    if (req->op == 9) {
        if (base < R2_START || base >= A3_LIMIT)
            return A3_BAD;
        req->metadata = r2_adjacent(base);
        return A3_OK;
    }
    if (req->op != 7 || !size || size >= R2_STRIDE || (size & MAP_4K_MASK))
        return A3_BAD;
    if (!base) {
        for (base = R2_START; base < A3_LIMIT; base += R2_STRIDE)
            if (r2_adjacent(base) >= size) break;
    }
    if (base < R2_START || base >= A3_LIMIT || (base & MAP_4K_MASK) ||
        r2_adjacent(base) < size)
        return A3_COLLISION;
    struct R2Mapping *r = AllocMem(sizeof(*r), MEMF_PUBLIC | MEMF_NO_EXPUNGE);
    if (!r) return A3_NOMEM;
    r->bytes = size == PAGE_SIZE ? size : size + PAGE_SIZE;
    ULONG flags = MEMF_PUBLIC | MEMF_CLEAR | MEMF_NO_EXPUNGE;
    if (size == PAGE_SIZE) flags |= MEMF_HWALIGNED;
    r->raw = AllocMem(r->bytes, flags);
    if (!r->raw) {
        FreeMem(r, sizeof(*r));
        return A3_NOMEM;
    }
    r->size = size;
    r->base = base;
    r->owner = owner;
    r->next = r2_mappings;
    r2_mappings = r;
    IPTR phys = ((IPTR)r->raw + MAP_4K_MASK) & ~(IPTR)MAP_4K_MASK;
    if (!a3_private_map((APTR)base, (APTR)phys, size, MAP_Readable | MAP_Writable, KB, TRUE, 0)) {
        if (r2_unmap(base, size, KB)) {
            r2_mappings = r->next;
            FreeMem(r->raw, r->bytes);
            FreeMem(r, sizeof(*r));
        }
        return A3_MMU;
    }
    req->base = base;
    return A3_OK;
}
