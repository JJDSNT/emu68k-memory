#!/usr/bin/env python3
"""Native contract source, not a hosted result and not runtime qualification."""
from common import *
import sys
architecture=sys.argv[1] if len(sys.argv)>1 else 'x86_64'
common=['rom/kernel/kernel.conf','rom/kernel/kernel_base.h','rom/kernel/allocpages.c','rom/kernel/freepages.c',
    'rom/kernel/initmemory.c','rom/kernel/statmemory.c','rom/kernel/kernel_mm.c','rom/kernel/virtualtophysical.c',
    'rom/kernel/createcontext.c','rom/kernel/mmakefile.src','rom/kernel/mm_linear.c']
specific={'x86_64':['arch/x86_64-pc/kernel/kernel_startup.c','arch/all-pc/kernel/kernel_mmap.c','arch/x86_64-pc/kernel/mmu.c','arch/x86_64-pc/kernel/mapglobal.c','arch/x86_64-pc/kernel/unmapglobal.c','developer/debug/test/smp/smpmmap.c'],
    'aarch64':['arch/aarch64-native/kernel/kernel_startup.c','arch/aarch64-native/kernel/mmu.c','arch/aarch64-native/kernel/mapglobal.c','arch/aarch64-native/kernel/unmapglobal.c','arch/aarch64-raspi/boot/mmakefile.src','arch/aarch64-raspi/boot/startup64.S']}
print('SOURCE_CONTRACTS',architecture,'revision',REVISION,'UTC',utc(),'runtime_measurements=NONE')
for name in common+specific[architecture]:
    path=SOURCE/name; print('\nFILE',name,'SHA256',sha(path))
    for n,line in enumerate(path.read_text(errors='replace').splitlines(),1): print(f'{n}: {line}')
print('\nALL SELECTED SOURCE REFERENCES: kb_PageSize / KrnInitMemory')
p=subprocess.run(['rtk','proxy','rg','-n','kb_PageSize|KrnInitMemory',str(SOURCE/'rom/kernel'),str(SOURCE/'arch'),'--glob','*.[ch]'],capture_output=True,text=True)
print(public(p.stdout)); print('SEARCH_EXIT',p.returncode)
