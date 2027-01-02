"""Apply the R2 emulator and JIT memory edits in the owned pinned source."""
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[2]/'.work/a2-native-x86_64-codex/source'
emu = root/'rom/m68kemu'


def edit(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new)


p = emu/'m68kemu_intern.h'
s = edit(p.read_text(), '    ULONG   mem_size;', '    ULONG   mem_size;\n    struct M68KAddressSpace *space;')
p.write_text(s)

p = emu/'m68kemu_memory.c'
s = p.read_text()
s = edit(s, '#include <aros/debug.h>', '#include <aros/debug.h>\n#include <aros/libcall.h>')
marker = 'struct M68KEmuContext *M68KEmu_CreateContextWithStack('
s = edit(s, marker, (here/'address-space.inc').read_text()+'\n'+marker)
s = edit(s, '    ULONG stack_size = requested_stack;',
         '    ULONG stack_size = requested_stack;\n'
         '    ULONG initial = M68KEMU_MEM_SIZE;\n'
         '    char preference[4];\n'
         '    BOOL elastic = GetVar((CONST_STRPTR)"M68KEMU_ELASTIC", (STRPTR)preference, sizeof(preference), 0) == 1\n'
         '                   && preference[0] == \'1\';')
s = edit(s, '    if (stack_size > M68KEMU_MEM_SIZE - M68KEMU_ROM_END - M68KEMU_HEAP_MIN_SPLIT)',
         '    if (stack_size > (elastic ? R2_LIMIT - R2_PAGE : M68KEMU_MEM_SIZE)\n'
         '                     - M68KEMU_ROM_END - M68KEMU_HEAP_MIN_SPLIT)')
start = s.index('    mem = (UBYTE *)AllocMem(M68KEMU_MEM_SIZE')
end = s.index('    m68k_gil_init(ctx);', start)
s = s[:start]+'''    ctx = (struct M68KEmuContext *)AllocMem(sizeof(*ctx), MEMF_CLEAR);
    if (!ctx)
        return NULL;
    if (elastic) {
        initial = (M68KEMU_ROM_END + stack_size + R2_PAGE - 1) & ~(R2_PAGE - 1);
        ctx->space = AllocMem(sizeof(*ctx->space), MEMF_PUBLIC | MEMF_CLEAR);
        if (!ctx->space || !r2_push(ctx->space, initial)) {
            if (ctx->space) FreeMem(ctx->space, sizeof(*ctx->space));
            FreeMem(ctx, sizeof(*ctx));
            return NULL;
        }
        ctx->space->floor = initial;
        mem = ctx->space->base;
        bug("[r2] START va=%p bytes=%lu\\n",mem,(unsigned long)initial);
    } else {
        mem = (UBYTE *)AllocMem(initial, MEMF_CLEAR | MEMF_31BIT);
        if (!mem) {
            FreeMem(ctx, sizeof(*ctx));
            return NULL;
        }
    }
'''+s[end:]
s = edit(s, 'ctx->mem_size = M68KEMU_MEM_SIZE;', 'ctx->mem_size = initial;')
s = edit(s, 'ctx->stack_top    = M68KEMU_MEM_SIZE;\n    ctx->stack_bottom = M68KEMU_MEM_SIZE - stack_size;',
         'ctx->stack_top    = initial;\n    ctx->stack_bottom = elastic ? M68KEMU_ROM_END : initial - stack_size;')
s = edit(s, 'm68k_write32(ctx, M68KEMU_CUSTOM_END + FB_NEXT, M68KEMU_ROM_END);',
         'm68k_write32(ctx, M68KEMU_CUSTOM_END + FB_NEXT, elastic ? 0 : M68KEMU_ROM_END);')
s = edit(s, '''    m68k_write32(ctx, M68KEMU_ROM_END + FB_NEXT, 0);
    m68k_write32(ctx, M68KEMU_ROM_END + FB_SIZE, ctx->heap_end - M68KEMU_ROM_END);''',
         '''    if (!elastic) {
        m68k_write32(ctx, M68KEMU_ROM_END + FB_NEXT, 0);
        m68k_write32(ctx, M68KEMU_ROM_END + FB_SIZE, ctx->heap_end - M68KEMU_ROM_END);
    }''')
s = edit(s, '    if (ctx->mem && !m68k_devices_busy(ctx)) FreeMem(ctx->mem, ctx->mem_size);',
         '''    if (ctx->mem && !m68k_devices_busy(ctx)) {
        if (ctx->space) {
            while (ctx->space->top)
                if (!r2_pop(ctx->space)) return; /* quarantined mapping */
            FreeMem(ctx->space, sizeof(*ctx->space));
            bug("[r2] END space returned\\n");
        } else
            FreeMem(ctx->mem, ctx->mem_size);
    } else if (ctx->space) {
        return; /* the device can still hold a native buffer */
    }''')
s = edit(s, '        m68k_write32(ctx, r->mh + M68K_MH_FREE, r->avail);',
         '        m68k_write32(ctx, r->mh + M68K_MH_FREE, r->avail);\n'
         '        if (ctx->space) m68k_write32(ctx, r->mh + M68K_MH_UPPER, r->end);')
s = edit(s, '/* AvailMem() for the regions requirements select */',
         '''/* The provider presently requires one contiguous native donor per append. */
static ULONG r2_available(struct M68KAddressSpace *space, ULONG flags)
{
    IPTR native = AvailMem(MEMF_PUBLIC | flags);
    ULONG room = r2_virtual_room(space);
    if (native <= R2_PAGE)
        return 0;
    native = (native - R2_PAGE) & ~(IPTR)(R2_PAGE - 1);
    return native < room ? native : room;
}

/* AvailMem() for the regions requirements select */''')
s = edit(s, '''        if (reqs & MEMF_LARGEST)
            res = v > res ? v : res;''',
         '''        if (ctx->space && i == RGN_FAST) {
            ULONG reserve = r2_available(ctx->space, reqs & (MEMF_LARGEST | MEMF_TOTAL));
            if (reqs & MEMF_TOTAL) {
                /* Current addressable RAM excludes hardware holes and root stack. */
                v -= (M68KEMU_CIA_END - M68KEMU_CIA_BASE)
                   + (M68KEMU_CUSTOM_END - M68KEMU_CUSTOM_BASE)
                   + (ctx->mem_size == ctx->space->floor ? 0 : ctx->space->floor - M68KEMU_ROM_END);
                v += reserve;
            } else if (reqs & MEMF_LARGEST) {
                if (reserve > M68KEMU_HEAP_HDR && reserve - M68KEMU_HEAP_HDR > v)
                    v = reserve - M68KEMU_HEAP_HDR;
            } else
                v += reserve;
        }
        if (reqs & MEMF_LARGEST)
            res = v > res ? v : res;''')
position = s.index('/* MEMF_CHIP comes from Chip RAM only')
s = s[:position]+'''static BOOL r2_grow(struct M68KEmuContext *ctx, ULONG needed)
{
    struct M68KAddressSpace *space = ctx->space;
    struct M68KHeapRegion *r = &ctx->rgn[RGN_FAST];
    ULONG start = space->size, last = r->free, prev = 0;
    if (ctx->eng_active || needed > R2_LIMIT - start)
        return FALSE;
    ULONG bytes = (needed + R2_PAGE - 1) & ~(R2_PAGE - 1);
    if (!r2_push(space, bytes))
        return FALSE;
    ctx->mem_size = ctx->heap_end = r->end = space->size;
    while (last) {
        prev = last;
        last = m68k_read32(ctx, last + FB_NEXT);
    }
    if (prev && prev + m68k_read32(ctx, prev + FB_SIZE) == start)
        m68k_write32(ctx, prev + FB_SIZE, space->size - prev);
    else {
        m68k_write32(ctx, start + FB_NEXT, 0);
        m68k_write32(ctx, start + FB_SIZE, bytes);
        if (prev) m68k_write32(ctx, prev + FB_NEXT, start);
        else r->free = start;
    }
    r->avail += bytes;
    heap_publish(ctx, r);
    bug("[r2] GROW va=%p before=%lu after=%lu\\n",ctx->mem,(unsigned long)start,(unsigned long)space->size);
    return TRUE;
}

static void r2_trim(struct M68KEmuContext *ctx)
{
    struct M68KAddressSpace *space = ctx->space;
    struct M68KHeapRegion *r = &ctx->rgn[RGN_FAST];
    if (ctx->eng_active || m68k_devices_busy(ctx))
        return;
    while (space->size > space->floor) {
        ULONG last = r->free, prev = 0;
        if (!last) return;
        while (m68k_read32(ctx, last + FB_NEXT)) {
            prev = last;
            last = m68k_read32(ctx, last + FB_NEXT);
        }
        ULONG first = space->top->start, old_end = space->size;
        if (last > first || last + m68k_read32(ctx, last + FB_SIZE) != old_end)
            return;
        /* A later append may reuse the same guest interval before another slice. */
        m68k_engine_invalidate_range(ctx, first, old_end - first);
        if (!r2_pop(space))
            return;
        if (last < first)
            m68k_write32(ctx, last + FB_SIZE, first - last);
        else if (prev)
            m68k_write32(ctx, prev + FB_NEXT, 0);
        else
            r->free = 0;
        r->avail -= old_end - first;
        ctx->mem_size = first;
        ctx->heap_end = r->end = first == space->floor ? ctx->stack_bottom : first;
        heap_publish(ctx, r);
        bug("[r2] TRIM va=%p before=%lu after=%lu\\n",ctx->mem,(unsigned long)old_end,(unsigned long)first);
    }
}

'''+s[position:]
s = edit(s, '''    if (!(requirements & MEMF_CHIP) &&
        (a = heap_alloc_in(ctx, &ctx->rgn[RGN_FAST], size, needed, requirements)))''',
         '''    if (!(requirements & MEMF_CHIP) &&
        ((a = heap_alloc_in(ctx, &ctx->rgn[RGN_FAST], size, needed, requirements)) ||
         (ctx->space && r2_grow(ctx, needed) &&
          (a = heap_alloc_in(ctx, &ctx->rgn[RGN_FAST], size, needed, requirements)))))''')
s = edit(s, '''    heap_publish(ctx, r);
}

/* Copy a seglist''', '''    heap_publish(ctx, r);
    if (ctx->space && r == &ctx->rgn[RGN_FAST])
        r2_trim(ctx);
}

/* Copy a seglist''')
# The root stack lies between the legacy window and the first extension.
s = edit(s, '''        (addr >= M68KEMU_ROM_BASE && addr < M68KEMU_ROM_END + M68KEMU_HEAP_HDR))''',
         '''        (addr >= M68KEMU_ROM_BASE && addr < M68KEMU_ROM_END + M68KEMU_HEAP_HDR) ||
        (ctx->space && addr >= ctx->stack_bottom && addr < ctx->space->floor + M68KEMU_HEAP_HDR))''')
p.write_text(s)
