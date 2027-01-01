#!/usr/bin/env python3
from common import *
import shutil,os,platform
def cmd(*args):
    p=subprocess.run(['rtk','proxy',*map(str,args)],capture_output=True,text=True)
    return dict(command=list(map(str,args)),exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
sdk=Path.home()/'aros-sdk'
files=['configure','configure.in','arch/x86_64-all/gcc_def','config/binutils_def',
       'rom/kernel/allocpages.c','rom/kernel/kernel_mm.c','rom/kernel/kernel_mmu.c',
       'rom/kernel/statmemory.c','rom/kernel/kernel.conf','rom/kernel/virtualtophysical.c',
       'arch/all-pc/kernel/kernel_mmap.c','arch/x86_64-pc/kernel/kernel_startup.c',
       'arch/x86_64-pc/kernel/mmu.c','arch/x86_64-pc/kernel/mapglobal.c','arch/x86_64-pc/kernel/unmapglobal.c',
       'arch/aarch64-native/kernel/kernel_startup.c','arch/aarch64-native/kernel/mmu.c',
       'developer/debug/test/smp/smpmmap.c','arch/x86_64-pc/boot/mmakefile.src']
inventory=dict(utc=utc(),source_revision=REVISION,source_files={name:sha(SOURCE/name) if (SOURCE/name).is_file() else 'NA' for name in files},
    host=dict(platform=platform.platform(),memory=Path('/proc/meminfo').read_text(),kvm=Path('/dev/kvm').exists()),
    current=[dict(link=str(p),resolved=str(p.resolve())) for p in sdk.glob('*/current')],
    pair_manifests=[str(p.relative_to(sdk)) for p in sdk.glob('*/**/pair.json')],
    tools={name:shutil.which(name) for name in ('qemu-system-x86_64','qemu-system-aarch64','xorriso','grub-mkrescue','nasm','mformat')},
    compilers={str(p):sha(p) for p in (PAIR/'crosstools/x86_64-aros-gcc',PAIR/'crosstools/x86_64-aros-g++')},
    registry=[l for l in (sdk/'WORKSPACES.md').read_text().splitlines() if str(WORK) in l],
    commands=[cmd('qemu-system-x86_64','--version'),cmd(PAIR/'crosstools/x86_64-aros-gcc','--version'),cmd('df','-B1','/','/mnt/c'),cmd('git','-C',SOURCE,'diff','--exit-code')])
print(json.dumps(inventory,indent=2))
print('\nNUMBERED SOURCE EVIDENCE, selected original revision, not runtime')
for name in files[2:]:
    path=SOURCE/name
    if not path.is_file(): continue
    print('\nFILE',name,'SHA256',sha(path))
    for n,line in enumerate(path.read_text(errors='replace').splitlines(),1):
        if name.endswith('kernel.conf') or name.endswith('gcc_def') or name.endswith('binutils_def') or any(key in line for key in ('kb_PageSize','ALLOCATOR_','USE_MMU','TLSF','mm_AllocPages','mm_FreePages','KrnPrepareMemory','identity','KrnMapGlobal','KrnUnmapGlobal','retained','never freed','Forbid','Permit','KrnVirtualToPhysical','InitMemory')):
            print(f'{n}: {line}')
