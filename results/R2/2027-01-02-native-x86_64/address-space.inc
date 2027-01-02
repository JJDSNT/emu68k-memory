/* PC investigation only. Shared by the interpreter and engine through ctx->mem.
 * Each successful append is owned independently and releases in reverse order.
 */
#define R2_PAGE 4096u
#define R2_LIMIT 0x80000000u /* bit 31 also carries temporary BOOPSI tag ownership */
struct R2Span {
    struct R2Span *prev;
    ULONG start, size;
};
struct M68KAddressSpace {
    struct R2Span *top;
    UBYTE *base;
    ULONG size, floor;
};

struct R2Request { IPTR op, base, size, owner, result; };

static BOOL r2_request(struct M68KAddressSpace *space, struct R2Request *r)
{
    APTR KernelBase = OpenResource("kernel.resource");
    if (!KernelBase)
        return FALSE;
    r->owner = (IPTR)space;
    int status;
    do {
        status = AROS_LC1(int,KrnA3Fixture,AROS_LCA(void *,r,A0),APTR,KernelBase,72,Kernel);
        if (status == 3) Reschedule();
    } while (status == 3);
    return status == 0;
}

static BOOL r2_push(struct M68KAddressSpace *space, ULONG size)
{
    struct R2Span *span = AllocMem(sizeof(*span), MEMF_PUBLIC | MEMF_NO_EXPUNGE);
    if (!span)
        return FALSE;
    struct R2Request request = { 7, (IPTR)space->base + space->size, size, 0, 0 };
    if (!r2_request(space, &request)) {
        FreeMem(span, sizeof(*span));
        return FALSE;
    }
    span->start = space->size;
    span->size = size;
    span->prev = space->top;
    space->top = span;
    space->base = (UBYTE *)(request.base - span->start);
    space->size += size;
    return TRUE;
}

static BOOL r2_pop(struct M68KAddressSpace *space)
{
    struct R2Span *span = space->top;
    struct R2Request request = { 8, (IPTR)space->base + span->start, span->size, 0, 0 };
    if (!r2_request(space, &request))
        return FALSE;
    space->size = span->start;
    space->top = span->prev;
    FreeMem(span, sizeof(*span));
    return TRUE;
}

static ULONG r2_virtual_room(struct M68KAddressSpace *space)
{
    struct R2Request request = { 9, (IPTR)space->base + space->size, 0, 0, 0 };
    if (!r2_request(space, &request)) return 0;
    IPTR remaining = R2_LIMIT - space->size;
    return request.result < remaining ? request.result : remaining;
}
