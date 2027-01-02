/* Research fixture only. Built together with its matching probe. */
#define A3_SLOT 64UL
#define A3_BASE (A3_SLOT << 39)
#define A3_LIMIT (A3_BASE + (1UL << 39))
#define A3_PAGE 4096UL
#define A3_RAW (2 * A3_PAGE)
#define A3_SLOTS 16
#define A3_PAGES 16
enum { A3_INFO, A3_RESERVE, A3_RESIZE, A3_COMMIT, A3_DECOMMIT, A3_RELEASE };
enum { A3_OK, A3_BAD, A3_COLLISION, A3_BUSY, A3_NOMEM, A3_MMU };
struct A3Request {
    IPTR op, base, size, offset, metadata;
};
