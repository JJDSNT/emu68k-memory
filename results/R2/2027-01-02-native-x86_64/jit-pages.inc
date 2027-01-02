/* Quiescent between slices. Prepare all replacements before publishing any. */
BOOL mj_tr_resize_pages(struct M68KEngDomain *dom, ULONG count, BOOL preserve)
{
    struct HJBackend *b = dom->code;
    uint32_t *marks = mj_alloc(count * sizeof(*marks));
    if (!marks) return FALSE;
    for (struct HJCpu *c = b->cpus; c; c = c->next) {
        c->pending = mj_alloc(sizeof(*c->st) + count);
        if (!c->pending) {
            for (struct HJCpu *done = b->cpus; done != c; done = done->next) {
                mj_free(done->pending, sizeof(*done->st) + count);
                done->pending = NULL;
            }
            mj_free(marks, count * sizeof(*marks));
            return FALSE;
        }
        memcpy(c->pending, c->st, sizeof(*c->st));
    }
    if (preserve)
        memcpy(marks, b->marks, dom->npages * sizeof(*marks));
    mj_free(b->marks, dom->npages * sizeof(*marks));
    b->marks = marks;
    for (struct HJCpu *c = b->cpus; c; c = c->next) {
        mj_free(c->st, c->st_bytes);
        c->st = c->pending;
        c->pending = NULL;
        c->st_bytes = sizeof(*c->st) + count;
        c->st->marks = marks;
    }
    return TRUE;
}

void mj_tr_map_grew(struct M68KEngDomain *dom)
{
    struct HJBackend *b = dom->code;
    for (struct HJCpu *c = b->cpus; c; c = c->next) {
        memcpy(c->st->pages, dom->pages, dom->npages);
        for (ULONG p = 0; p < dom->npages; p++)
            if (b->marks[p])
                c->st->pages[p] |= M68KJIT_PAGE_WRITE_HOST;
        c->st->limit = mj_fast_limit(dom);
    }
}
