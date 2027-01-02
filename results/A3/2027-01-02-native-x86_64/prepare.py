"""Instrument the owned source only; keep a reproducible patch."""
from pathlib import Path
import subprocess

evidence = Path(__file__).resolve().parent
work = evidence.parents[2] / '.work/a2-native-x86_64-codex'
source = work / 'source'
arch = source / 'arch/x86_64-pc/kernel'

def git(*args):
    return subprocess.check_output(['rtk', 'proxy', 'git', '-C', str(source), *args], text=True)

assert git('rev-parse', 'HEAD').strip() == 'd96306948f915be86de7628784408d8e57e6074c'
assert git('branch', '--show-current').strip() == 'codex/a3-native'
assert not git('diff', 'HEAD')

def split(file, function, private, parameters, arguments, guard):
    p = arch / file
    old = p.read_text()
    start = old.index('AROS_LH', old.index('/* See rom/kernel/'))
    begin = old.index('    AROS_LIBFUNC_INIT\n', start)
    end = old.index('    AROS_LIBFUNC_EXIT', begin)
    decl = old[start:begin]
    body = old[begin + len('    AROS_LIBFUNC_INIT\n'):end]
    file_header = old[:start]
    helper = f'{function}int {private}({parameters}, struct KernelBase *KernelBase)\n{{\n'
    p.write_text(file_header + helper + body + '}\n\n' + decl +
                 '    AROS_LIBFUNC_INIT\n' +
                 f'    if ({guard}) return 0;\n' +
                 f'    return {private}({arguments}, KernelBase);\n' +
                 '    AROS_LIBFUNC_EXIT\n}\n')

guard = 'a3_protected((IPTR)virt, length)'
split('mapglobal.c', 'static ', 'a3_private_map',
      'void *virt, void *phys, uint32_t length, KRN_MapAttr flags',
      'virt, phys, length, flags', guard)
split('unmapglobal.c', '', 'a3_private_unmap', 'void *virt, uint32_t length',
      'virt, length', guard)
p = arch / 'mapglobal.c'
s = p.read_text()
guard_code = """/* Guard the full boot-designated slot, including every reserved hole. */
int a3_protected(IPTR address, uint32_t length)
{
    const IPTR start = address & ((1UL << 48) - 1);
    return length && start < A3_LIMIT && start + length > A3_BASE;
}
"""
p.write_text(s.replace('#define MAP_2M_SHIFT', (evidence/'private.h').read_text() +
                       '\n' + guard_code + '\n#define MAP_2M_SHIFT', 1)
             + '\n' + (evidence/'kernel.inc').read_text())
p = arch / 'unmapglobal.c'
s = p.read_text()
p.write_text(s.replace('extern int Kernel_13_KrnIsSuper(void);',
                       'extern int Kernel_13_KrnIsSuper(void);\nint a3_protected(IPTR, uint32_t);', 1))
p = arch / 'setprotection.c'
s = p.read_text()
p.write_text(s.replace('extern int Kernel_13_KrnIsSuper(void);',
                       'extern int Kernel_13_KrnIsSuper(void);\nint a3_protected(IPTR, uint32_t);', 1)
              .replace('    if (!length)', '    if (!length || a3_protected((IPTR)address, length))', 1))
p = arch / 'mmu.c'
s = p.read_text()
sig = 'void core_ProtPage(intptr_t addr, char p, char rw, char us)\n{'
assert sig in s
p.write_text(s.replace(sig, 'int a3_protected(IPTR, uint32_t);\n\n'+sig+
                       '\n    if (a3_protected((IPTR)addr, 4096)) return;\n', 1))
p = source / 'rom/kernel/kernel.conf'
s = p.read_text()
assert s.count('##end functionlist') == 1
p.write_text(s.replace('##end functionlist',
                       'int KrnA3Fixture(void *request) (A0)\n##end functionlist'))
(evidence/'kernel.patch').write_text(git('diff'))
