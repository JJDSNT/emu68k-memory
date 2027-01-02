"""Derive A3.5 from the frozen A3.4 research overlay."""
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
source = here.parents[2] / '.work/a2-native-x86_64-codex/source'


def git(*args):
    return subprocess.check_output(['rtk', 'proxy', 'git', '-C', source, *args], text=True)


assert git('rev-parse', 'HEAD').strip() == 'd96306948f915be86de7628784408d8e57e6074c'
assert git('branch', '--show-current').strip() == 'codex/a35-native'
assert git('diff', 'HEAD') == (here.parent/'2027-01-02-native-x86_64-robustness/kernel.patch').read_text()


def edit(old, new):
    global code
    assert code.count(old) == 1, old
    code = code.replace(old, new)


p = source/'rom/kernel/tlsf.c'
code = p.read_text()
edit('void * tlsf_malloc_aligned(', (here/'placement.inc').read_text()+'\nvoid * tlsf_malloc_aligned(')
edit('ptr = a34_aligned_page(mhe, flags);', 'ptr = a35_aligned_page(mhe, *flags);')
p.write_text(code+'\n'+(here/'fragmentation.inc').read_text())

p = source/'arch/x86_64-pc/kernel/mapglobal.c'
code = p.read_text()
edit('    int i;\n};', '    int i;\n    int limit;\n    IPTR bytes;\n};')
edit('pool->i < pool->n', 'pool->i < pool->limit')
edit('pt_pool_create(int count)', 'pt_pool_create(int count, BOOL owned, IPTR faults)')
edit('    p->i = 0;', '    p->i = 0;\n    p->limit = count;\n    p->bytes = owned ? PAGE_SIZE : PAGE_SIZE * 2;')
edit('        IPTR raw = (IPTR)AllocMem(PAGE_SIZE * 2, MEMF_PUBLIC | MEMF_CLEAR);',
     '        if ((faults & 16) && i == 1) break; /* partial pool fill */\n'
     '        ULONG flags = MEMF_PUBLIC | MEMF_CLEAR;\n'
     '        if (owned) flags |= MEMF_HWALIGNED | MEMF_NO_EXPUNGE;\n'
     '        IPTR raw = (IPTR)AllocMem(p->bytes, flags);')
edit('        if (!raw)\n            break;', '        if (!raw)\n            break;\n'
     '        if (owned && (raw & MAP_4K_MASK)) {\n'
     '            FreeMem((APTR)raw, p->bytes);\n            break;\n        }')
edit('FreeMem((APTR)p->raw[i], PAGE_SIZE * 2);\n        FreeMem(p,', 'FreeMem((APTR)p->raw[i], p->bytes);\n        FreeMem(p,')
edit('    return p;\n}', '    if (faults & 8) p->limit = 1; /* stop after installing one parent */\n    return p;\n}')
edit('FreeMem((APTR)p->raw[i], PAGE_SIZE * 2);\n\n    FreeMem(p,', 'FreeMem((APTR)p->raw[i], p->bytes);\n\n    FreeMem(p,')
edit('* counted from the live tables without the lock. Tables are only ever added,\n'
        ' * never freed, so a concurrent edit can only lower the real need and the count\n'
        ' * is an upper bound. For a range whose tables already exist it is 0.',
     '* counted from the live tables without the table lock. Outside the private\n'
     ' * slot table storage is never reclaimed. Inside it, the registry lock\n'
     ' * covers both preflight and mutation. The two domains do not intersect.')
edit('    *pool = pt_pool_create(need);', '    *pool = pt_pool_create(need, FALSE, 0);')
edit('/* See rom/kernel/mapglobal.c for documentation. */',
     (here/'retire.inc').read_text()+'\n/* See rom/kernel/mapglobal.c for documentation. */')
edit('uint32_t length, KRN_MapAttr flags, struct KernelBase *KernelBase)',
     'uint32_t length, KRN_MapAttr flags, struct KernelBase *KernelBase, BOOL owned, IPTR faults)')
edit('    if (core_PTPoolPrepare(vaddr, vaddr + maplen, paddr, FALSE, &pool))\n        return 0;',
     '    if (owned) {\n'
     '        int need = pt_needed(vaddr, vaddr + maplen, paddr, FALSE);\n'
     '        pool = need ? pt_pool_create(need, TRUE, faults) : NULL;\n'
     '        if (need && !pool) return 0;\n'
     '        if (faults & 16) { core_PTPoolDispose(pool); return 0; }\n'
     '    } else if (core_PTPoolPrepare(vaddr, vaddr + maplen, paddr, FALSE, &pool))\n'
     '        return 0;')
edit('return a3_private_map(virt, phys, length, flags, KernelBase);',
     'return a3_private_map(virt, phys, length, flags, KernelBase, FALSE, 0);')
edit('int a3_private_unmap(void *, uint32_t, struct KernelBase *);',
     'int a3_private_unmap(void *, uint32_t, struct KernelBase *, BOOL);\n'
     'BOOL a35_fragmentation(IPTR *, IPTR *, IPTR *);')
edit('    if (req->op == A3_INFO) {',
     '    if (req->op == 6) /* bounded isolated allocator probe */\n'
     '        return a35_fragmentation(&req->size, &req->offset, &req->metadata) ? A3_OK : A3_BAD;\n'
     '    if (req->op == A3_INFO) {')
assert code.count('a3_private_unmap(target, A3_PAGE, KernelBase)') == 2
code = code.replace('a3_private_unmap(target, A3_PAGE, KernelBase)', 'a3_private_unmap(target, A3_PAGE, KernelBase, TRUE)')
edit('MAP_Readable | MAP_Writable, KernelBase) || (req->size & 4))',
     'MAP_Readable | MAP_Writable, KernelBase, TRUE, req->size) || (req->size & 4))')
p.write_text(code)

p = source/'arch/x86_64-pc/kernel/unmapglobal.c'
code = p.read_text()
edit('int a3_protected(IPTR, uint32_t);', 'int a3_protected(IPTR, uint32_t);\nvoid a35_retire_tables(IPTR, APTR [3]);')
edit('uint32_t length, struct KernelBase *KernelBase)', 'uint32_t length, struct KernelBase *KernelBase, BOOL owned)')
edit('    APTR ssp = NULL;', '    APTR ssp = NULL;\n    APTR retired[3] = { NULL, NULL, NULL };')
edit('    if (core_PTPoolPrepare(vaddr, vend, 0, TRUE, &pool))',
     '    if (owned && (Kernel_13_KrnIsSuper() || IDNESTCOUNT_GET >= 0)) return 0;\n'
     '    if (core_PTPoolPrepare(vaddr, vend, 0, TRUE, &pool))')
edit('    ret = core_UnmapGlobal(vaddr, vend, pool);',
     '    ret = core_UnmapGlobal(vaddr, vend, pool);\n'
     '    if (ret == 0 && owned) a35_retire_tables(vaddr, retired);')
edit('    if (ssp)\n        Permit();',
     '    for (unsigned i = 0; i < 3; ++i)\n'
     '        if (retired[i]) FreeMem(retired[i], PAGE_SIZE);\n\n'
     '    if (ssp)\n        Permit();')
edit('return a3_private_unmap(virt, length, KernelBase);', 'return a3_private_unmap(virt, length, KernelBase, FALSE);')
p.write_text(code)
(here/'kernel.patch').write_text(git('diff', 'HEAD'))
