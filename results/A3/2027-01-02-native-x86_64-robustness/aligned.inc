/* Private single-page path within the existing TLSF aligned callback.
 * Reuse TLSF allocation, coalescing/free and shrinking. The caller holds
 * the ordinary Exec per-header lock, or the callback's existing semaphore.
 */
void tlsf_freevec(struct MemHeaderExt *, APTR);
void *tlsf_realloc(struct MemHeaderExt *, APTR, IPTR);

static APTR a34_aligned_page(struct MemHeaderExt *mhe, ULONG *flags)
{
    tlsf_t *tlsf = mhe->mhe_UserData;
    const IPTR page = 4096, header = ROUNDUP(sizeof(hdr_t));
    const IPTR min_prefix = ROUNDUP(sizeof(bhdr_t));
    ULONG raw_flags = *flags & ~(MEMF_CLEAR | MEMF_HWALIGNED);
    UBYTE *raw = tlsf_malloc(mhe, 2 * page + min_prefix, &raw_flags);
    if (!raw) return NULL;
    UBYTE *aligned = (UBYTE *)(((IPTR)raw + page - 1) & ~(page - 1));
    IPTR gap = aligned - raw;
    if (gap && gap < min_prefix) { aligned += page; gap += page; }
    if (gap) {
        bhdr_t *b = MEM_TO_BHDR(raw);
        IPTR old_size = GET_SIZE(b);
        bhdr_t *next = GET_NEXT_BHDR(b, old_size);
        bhdr_t *aligned_header = MEM_TO_BHDR(aligned);
        SET_SIZE(b, gap - header);
        aligned_header->header.prev = b;
        SET_SIZE_AND_FLAGS(aligned_header, old_size - gap, THIS_BUSY | PREV_BUSY);
        next->header.prev = aligned_header;
        SET_BUSY_PREV_BLOCK(next);
        tlsf_freevec(mhe, raw);
        /* Consistent with the existing shrink path's old-size minus
           new-size charge: prefix header bytes return to the pool budget. */
        tlsf->free_size += header;
        mhe->mhe_MemHeader.mh_Free = tlsf->free_size;
    }
    aligned = tlsf_realloc(mhe, aligned, page);
    if (*flags & MEMF_CLEAR) bzero(aligned, page);
    return aligned;
}
