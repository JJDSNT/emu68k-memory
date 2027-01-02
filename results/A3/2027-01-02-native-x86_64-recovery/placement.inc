/* Single-page use of the existing TLSF lists. No temporary busy block.
 * The aligned callback holds the same lock as the old staging path.
 */
static APTR a35_aligned_page(struct MemHeaderExt *mhe, ULONG flags)
{
    tlsf_t *tlsf = mhe->mhe_UserData;
    const IPTR page = 4096, header = ROUNDUP(sizeof(hdr_t));
    const IPTR split_min = ROUNDUP(sizeof(bhdr_t));
    int first_fl, first_sl;
    MAPPING_INSERT(page, &first_fl, &first_sl);

    for (int fl = first_fl; fl < REAL_FLI; ++fl) {
        if (!(tlsf->flbitmap & ((IPTR)1 << fl)))
            continue;
        for (int sl = fl == first_fl ? first_sl : 0; sl < MAX_SLI; ++sl) {
            for (bhdr_t *b = tlsf->matrix[fl][sl]; b; b = b->free_node.next) {
                IPTR start = (IPTR)b->mem;
                IPTR at = (start + page - 1) & ~(page - 1);
                IPTR prefix = at - start;
                if (prefix && prefix < split_min) {
                    at += page;
                    prefix += page;
                }
                IPTR size = GET_SIZE(b);
                if (size < prefix + page)
                    continue;

                bhdr_t *next = GET_NEXT_BHDR(b, size);
                bhdr_t *used = MEM_TO_BHDR((APTR)at);
                REMOVE_HEADER(mhe, tlsf, b, fl, sl);
                if (prefix) {
                    used->header.prev = b;
                    SET_SIZE_AND_FLAGS(used, size - prefix, THIS_BUSY | PREV_FREE);
                    SET_SIZE(b, prefix - header);
                    INSERT_FREE_BLOCK(mhe, tlsf, b);
                } else {
                    SET_BUSY_BLOCK(used);
                }

                if (size - prefix - page >= split_min) {
                    bhdr_t *tail = GET_NEXT_BHDR(used, page);
                    SET_SIZE(used, page);
                    tail->header.prev = used;
                    SET_SIZE_AND_FLAGS(tail, size - prefix - page - header, THIS_FREE | PREV_BUSY);
                    next->header.prev = tail;
                    SET_FREE_PREV_BLOCK(next);
                    INSERT_FREE_BLOCK(mhe, tlsf, tail);
                } else {
                    next->header.prev = used;
                    SET_BUSY_PREV_BLOCK(next);
                }

                tlsf->free_size -= GET_SIZE(used);
                mhe->mhe_MemHeader.mh_Free = tlsf->free_size;
                if (flags & MEMF_CLEAR)
                    bzero(used->mem, page);
                return used->mem;
            }
        }
    }
    return NULL;
}
