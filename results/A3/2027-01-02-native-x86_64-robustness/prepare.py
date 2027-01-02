"""Apply the A3.4 delta to the verified, already applied A3 fixture."""
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
source = here.parents[2]/'.work/a2-native-x86_64-codex/source'

def git(*args):
    return subprocess.check_output(['rtk','proxy','git','-C',str(source),*args],text=True)

assert git('rev-parse','HEAD').strip()=='d96306948f915be86de7628784408d8e57e6074c'
assert git('branch','--show-current').strip()=='codex/a34-native'
assert git('diff','HEAD') == (here.parent/'2027-01-02-native-x86_64/kernel.patch').read_text()

def edit(path, old, new, count=1):
    p=source/path
    s=p.read_text()
    assert s.count(old)>=count, (path,old)
    p.write_text(s.replace(old,new,count))

edit('rom/exec/allocmem.c',
     '    if (PrivExecBase(SysBase)->IntFlags & EXECF_MungWall)\n        byteSize += MUNGWALL_TOTAL_SIZE;',
     '    if (PrivExecBase(SysBase)->IntFlags & EXECF_MungWall)\n    {\n'
     '        if (requirements & MEMF_HWALIGNED) return NULL; /* private experiment */\n'
     '        byteSize += MUNGWALL_TOTAL_SIZE;\n    }')
edit('rom/exec/memory_nommu.c', 'if (mhe->mhe_Alloc)',
     'if (mhe->mhe_Alloc && (!(flags & MEMF_HWALIGNED) ||\n'
     '                (byteSize == 4096 && mhe->mhe_AllocAligned)))')
edit('rom/exec/memory_nommu.c','res = mhe->mhe_Alloc(mhe, byteSize, &flags);',
     'res = (flags & MEMF_HWALIGNED) ? mhe->mhe_AllocAligned(mhe, byteSize, 4096, &flags)\n'
     '                                          : mhe->mhe_Alloc(mhe, byteSize, &flags);',2)
edit('rom/exec/memory_nommu.c','        else\n        {\n            res = stdAlloc',
     '        else if (!(flags & MEMF_HWALIGNED))\n        {\n            res = stdAlloc')
edit('rom/kernel/tlsf.c','void * tlsf_malloc_aligned(',
     (here/'aligned.inc').read_text()+'\nvoid * tlsf_malloc_aligned(')
edit('rom/kernel/tlsf.c','    /* Adjust align to the top nearest power of two */',
     '    if (size == 4096 && align == 4096 && flags && (*flags & MEMF_HWALIGNED)) {\n'
     '        ptr = a34_aligned_page(mhe, flags);\n'
     '        if (((ULONG)(IPTR)mhe->mhe_MemHeader.mh_First) & MEMF_SEM_PROTECTED)\n'
     '            ReleaseSemaphore((struct SignalSemaphore *)mhe->mhe_MemHeader.mh_Node.ln_Name);\n'
     '        return ptr;\n    }\n\n    /* Adjust align to the top nearest power of two */')
path='arch/x86_64-pc/kernel/mapglobal.c'
edit(path,'IPTR offset; APTR raw;', 'IPTR offset; APTR raw; IPTR bytes;')
edit(path,'FreeMem(region->pages[found].raw, A3_RAW);',
     'FreeMem(region->pages[found].raw, region->pages[found].bytes);')
edit(path,'    APTR raw = AllocMem(A3_RAW, MEMF_PUBLIC | MEMF_CLEAR | MEMF_NO_EXPUNGE);',
     '    if (req->size & 2) return A3_NOMEM; /* injected before alloc */\n'
     '    IPTR bytes = req->size & 1 ? A3_PAGE : A3_RAW;\n'
     '    ULONG flags = MEMF_PUBLIC | MEMF_CLEAR | MEMF_NO_EXPUNGE;\n'
     '    if (req->size & 1) flags |= MEMF_HWALIGNED;\n'
     '    APTR raw = AllocMem(bytes, flags);')
edit(path,'    IPTR page = ((IPTR)raw + A3_PAGE - 1) & ~(A3_PAGE - 1);',
     '    if ((req->size & 1) && ((IPTR)raw & (A3_PAGE - 1))) {\n'
     '        FreeMem(raw, bytes); return A3_BAD;\n    }\n'
     '    IPTR page = ((IPTR)raw + A3_PAGE - 1) & ~(A3_PAGE - 1);')
edit(path,'    region->pages[vacant].raw = raw;',
     '    region->pages[vacant].raw = raw;\n    region->pages[vacant].bytes = bytes;')
edit(path,'MAP_Readable | MAP_Writable, KernelBase)) {',
     'MAP_Readable | MAP_Writable, KernelBase) || (req->size & 4)) {')
edit(path,'            FreeMem(raw, A3_RAW);','            FreeMem(raw, bytes);')
(here/'kernel.patch').write_text(git('diff','HEAD'))
