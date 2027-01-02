"""Integrate stable-base resizing into the PC JIT research module."""
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parents[2]/'.work/a2-native-x86_64-codex/source'
emu = source/'rom/m68kemu'
jit = source/'workbench/libs/m68kjit'


def edit(path, old, new):
    s = path.read_text()
    assert s.count(old) == 1, old
    path.write_text(s.replace(old, new))


edit(emu/'m68kemu_engine.h', '#define M68KENG_CAP_FPU_EXC 0x00000080UL',
     '#define M68KENG_CAP_RESIZE 0x00000100UL /* private R2 stable-base bound publication */\n'
     '#define M68KENG_CAP_FPU_EXC 0x00000080UL')
edit(emu/'m68kemu_engine.c', 'if (m->size_of && lo ==', 'if (m->size_of && m->size == ctx->mem_size && lo ==')
edit(emu/'m68kemu_engine.c', '    ctx->eng_host.size_of = sizeof(ctx->eng_host);',
     '''    if (ctx->space) {
        if (!(ops->caps & M68KENG_CAP_RESIZE))
            return "the engine does not offer elastic bounds";
        caps |= M68KENG_CAP_RESIZE;
    }
    ctx->eng_host.size_of = sizeof(ctx->eng_host);''')

edit(jit/'m68kjit_intern.h', '    ULONG map_generation;', '    ULONG map_generation;\n    BOOL resize_enabled;')
edit(jit/'m68kjit_intern.h', 'void mj_tr_map_changed(struct M68KEngDomain *dom);',
     '''void mj_tr_map_changed(struct M68KEngDomain *dom);
BOOL mj_tr_resize_pages(struct M68KEngDomain *dom, ULONG count, BOOL preserve);
void mj_tr_map_grew(struct M68KEngDomain *dom);''')
p = jit/'m68kjit_engine.c'
edit(p, '    dom->fpu_enabled =', '    dom->resize_enabled = (required_caps & M68KENG_CAP_RESIZE) != 0;\n    dom->fpu_enabled =')
edit(p, '    M68KENG_CAP_BASE | M68KENG_CAP_FPU | M68KENG_CAP_FPU_EXC,',
     '    M68KENG_CAP_BASE | M68KENG_CAP_FPU | M68KENG_CAP_FPU_EXC | M68KENG_CAP_RESIZE,')
s = p.read_text()
start=s.index('/* A changed map is checked again:')
end=s.index('/* Minimum bytes', start)
s=s[:start]+'''/* Negotiate stable-base resizing explicitly. A pure growth with the same
   special ranges leaves cached fetch dependencies valid. */
static LONG mj_prepare_map(struct M68KEngDomain *dom)
{
    const struct M68KEngMap *map = dom->map;
    if (map->generation == dom->map_generation)
        return M68KENG_OK;
    if (map->base != dom->base || !mj_map_valid(map) ||
        (map->size != dom->size && !dom->resize_enabled))
        return M68KENG_ERR_ARG;

    BOOL preserve = map->size > dom->size && map->num_ranges == dom->num_ranges &&
                    memcmp(map->ranges, dom->ranges, map->num_ranges * sizeof(map->ranges[0])) == 0;
    ULONG count = ((uint64_t)map->size + (1u << M68KJIT_PAGE_SHIFT) - 1) >> M68KJIT_PAGE_SHIFT;
    if (count != dom->npages) {
        UBYTE *pages = mj_alloc(count);
        if (!pages) return M68KENG_ERR_NOMEM;
        if (!mj_tr_resize_pages(dom, count, preserve)) {
            mj_free(pages, count);
            return M68KENG_ERR_NOMEM;
        }
        mj_free(dom->pages, dom->npages);
        dom->pages = pages;
        dom->npages = count;
    }
    dom->size = map->size;
    mj_map_take(dom);
    if (preserve) mj_tr_map_grew(dom);
    else mj_tr_map_changed(dom);
    return M68KENG_OK;
}

'''+s[end:]
old='''    if (dom->size < need || step->pc > dom->size - need)
        return M68KENG_ERR_UNSUPPORTED;
    err = mj_prepare_map(dom);
    if (err != M68KENG_OK)
        return err;'''
new='''    err = mj_prepare_map(dom);
    if (err != M68KENG_OK)
        return err;
    if (dom->size < need || step->pc > dom->size - need)
        return M68KENG_ERR_UNSUPPORTED;'''
assert old in s
p.write_text(s.replace(old,new))

p = jit/'m68kjit_translate.c'
edit(p, '    uint32_t marks[];', '    uint32_t *marks;')
edit(p, '    struct HJState *st;\n    size_t st_bytes;\n    struct M68KEngCPU *owner;', '    struct HJState *st;\n    struct HJState *pending;\n    size_t st_bytes;\n    struct M68KEngCPU *owner;')
edit(p, '    mj_free(b, sizeof(*b) + b->dom->npages * sizeof(*b->marks));',
     '    mj_free(b->marks, b->dom->npages * sizeof(*b->marks));\n    mj_free(b, sizeof(*b));')
edit(p, 'b = mj_alloc(sizeof(*b) + dom->npages * sizeof(*b->marks));', 'b = mj_alloc(sizeof(*b));')
edit(p, '    b->dom = dom;', '    b->dom = dom;\n    b->marks = mj_alloc(dom->npages * sizeof(*b->marks));')
edit(p, '    if (!b->code || !b->blocks || !b->guest_bytes || !b->scratch || !b->trans)',
     '    if (!b->marks || !b->code || !b->blocks || !b->guest_bytes || !b->scratch || !b->trans)')
edit(p, 'static ULONG count_before(', (here/'jit-pages.inc').read_text()+'\nstatic ULONG count_before(')
