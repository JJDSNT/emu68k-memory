/* Compiled into the PC mapper in the experimental kernel only. */
struct A3Region {
    struct Task *owner;
    IPTR base, size;
    struct { IPTR offset; APTR raw; } pages[A3_PAGES];
};
static struct A3Region regions[A3_SLOTS];
static int registry_busy;
static int arena_ready;

int a3_private_unmap(void *, uint32_t, struct KernelBase *);

static int intersect(IPTR a, IPTR n, IPTR b, IPTR m)
{
    return a < b + m && b < a + n;
}

static int a3_execute(struct A3Request *req, struct KernelBase *KernelBase)
{
    if (!arena_ready) {
        if (!__KernBootPrivate->MMU.mmu_PML4 ||
            ((struct PML4E *)__KernBootPrivate->MMU.mmu_PML4)[A3_SLOT].p)
            return A3_COLLISION;
        arena_ready = 1;
    }
    if (req->op == A3_INFO) {
        req->base = A3_BASE;
        req->size = A3_LIMIT - A3_BASE;
        req->metadata = sizeof(regions) + sizeof(registry_busy) + sizeof(arena_ready);
        return A3_OK;
    }
    if (req->base < A3_BASE || req->base >= A3_LIMIT || req->base % A3_PAGE)
        return A3_BAD;
    struct A3Region *region = NULL, *empty = NULL;
    struct Task *owner = FindTask(NULL);
    for (int i = 0; i < A3_SLOTS; ++i) {
        if (!regions[i].owner) {
            if (!empty) empty = &regions[i];
        } else if (regions[i].base == req->base && regions[i].owner == owner) {
            region = &regions[i];
        }
    }
    if (req->op == A3_RESERVE || req->op == A3_RESIZE) {
        if (!req->size || req->size % A3_PAGE ||
            req->size > A3_LIMIT - req->base)
            return A3_BAD;
        if (req->op == A3_RESERVE && region)
            return A3_COLLISION;
        if (req->op == A3_RESIZE && !region)
            return A3_BAD;
        for (int i = 0; i < A3_SLOTS; ++i)
            if (regions[i].owner && &regions[i] != region &&
                intersect(req->base, req->size, regions[i].base, regions[i].size))
                return A3_COLLISION;
        if (!region) {
            if (!empty) return A3_NOMEM;
            region = empty;
        }
        for (int i = 0; i < A3_PAGES; ++i)
            if (region->pages[i].raw && region->pages[i].offset >= req->size)
                return A3_BUSY;
        region->owner = owner;
        region->base = req->base;
        region->size = req->size;
        return A3_OK;
    }
    if (!region)
        return A3_BAD;
    if (req->op == A3_RELEASE) {
        for (int i = 0; i < A3_PAGES; ++i)
            if (region->pages[i].raw) return A3_BUSY;
        memset(region, 0, sizeof(*region));
        return A3_OK;
    }
    if (req->offset >= region->size || req->offset % A3_PAGE)
        return A3_BAD;
    int found = -1, vacant = -1;
    for (int i = 0; i < A3_PAGES; ++i) {
        if (!region->pages[i].raw) vacant = i;
        else if (region->pages[i].offset == req->offset) found = i;
    }
    APTR target = (APTR)(region->base + req->offset);
    if (req->op == A3_DECOMMIT) {
        if (found < 0) return A3_BAD;
        if (!a3_private_unmap(target, A3_PAGE, KernelBase)) return A3_MMU;
        FreeMem(region->pages[found].raw, A3_RAW);
        region->pages[found].raw = NULL;
        return A3_OK;
    }
    if (req->op != A3_COMMIT) return A3_BAD;
    if (found >= 0) return A3_COLLISION;
    if (vacant < 0) return A3_NOMEM;
    APTR raw = AllocMem(A3_RAW, MEMF_PUBLIC | MEMF_CLEAR | MEMF_NO_EXPUNGE);
    if (!raw) return A3_NOMEM;
    IPTR page = ((IPTR)raw + A3_PAGE - 1) & ~(A3_PAGE - 1);
    region->pages[vacant].raw = raw;
    region->pages[vacant].offset = req->offset;
    if (!a3_private_map(target, (APTR)page, A3_PAGE,
                        MAP_Readable | MAP_Writable, KernelBase)) {
        /* A failed mapper can have installed a prefix. Retain until rollback. */
        if (a3_private_unmap(target, A3_PAGE, KernelBase)) {
            FreeMem(raw, A3_RAW);
            region->pages[vacant].raw = NULL;
        }
        return A3_MMU;
    }
    return A3_OK;
}

AROS_LH1(int, KrnA3Fixture,
    AROS_LHA(void *, request, A0),
    struct KernelBase *, KernelBase, 72, Kernel)
{
    AROS_LIBFUNC_INIT
    if (!request || Kernel_13_KrnIsSuper() || IDNESTCOUNT_GET >= 0)
        return A3_BAD;
    if (__atomic_exchange_n(&registry_busy, 1, __ATOMIC_ACQUIRE))
        return A3_BUSY;
    int status = a3_execute(request, KernelBase);
    __atomic_store_n(&registry_busy, 0, __ATOMIC_RELEASE);
    return status;
    AROS_LIBFUNC_EXIT
}
