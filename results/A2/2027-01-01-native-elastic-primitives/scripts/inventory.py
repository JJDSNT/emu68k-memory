from common import *
raw=CAMPAIGN/'raw'; raw.mkdir(exist_ok=True)
paths=[]
for target in WORKS:
    old=WORKS[target]
    if target=='x86_64':
        paths += [old/'references/pc-k0-prepared.img',old/'toolchain/x86_64-aros-gcc',old/'build/bin/pc-x86_64-smp/AROS/Libs/m68kemu.library']
        paths += list((old/'boot-inputs').iterdir())
        paths += [HOME/'aros-crt/.work/b-pc-smp/bin/pc-x86_64-smp/AROS/Libs/m68kjit.library']
    else:
        paths += [old/'references/prepared.img',HOME/'aros-sdk/raspi-aarch64/2026-12-24-8ccf1f6826-gcc16.2/crosstools/aarch64-aros-gcc',HOME/'aros-crt/.work/a64/control/Libs/m68kjit.library',HOME/'aros-crt/.work/a64/control/Libs/m68kemu.library']
        paths += list((old/'boot').iterdir())
report=dict(utc=utc(),inventory_before_new_build=True,artifacts=[dict(path=str(p),present=p.is_file(),bytes=p.stat().st_size if p.is_file() else None,sha256=sha(p) if p.is_file() else None) for p in paths])
for name in ['qemu-system-x86_64','qemu-system-aarch64']:
    report[name]=subprocess.check_output(['rtk','proxy',name,'--version'],text=True).splitlines()[0]
(raw/'inventory.json').write_text(public(json.dumps(report,indent=2))+'\n')
print('Existing native boot/SDK/volume/compiler/library inputs inventoried',len(paths))
files=['compiler/include/exec/memory.h','rom/exec/memory_nommu.c','rom/exec/memory.c','rom/kernel/kernel.conf','rom/kernel/virtualtophysical.c','rom/kernel/allocpages.c','rom/kernel/statmemory.c','arch/x86_64-pc/kernel/mapglobal.c','arch/x86_64-pc/kernel/unmapglobal.c','arch/aarch64-native/kernel/mmu.c','arch/aarch64-native/kernel/mapglobal.c','arch/aarch64-native/kernel/unmapglobal.c','arch/aarch64-raspi/boot/mmu.c','rom/m68kemu/m68kemu_engine.h','rom/m68kemu/m68kemu_intern.h','rom/m68kemu/m68kemu_memory.c','workbench/system/VMM/vmm.lib/allocvmem.c']
out=[]
for name in files:
    p=SOURCE/name; text=p.read_text(errors='replace'); out += ['FILE '+name+' SHA256 '+sha(p),*['%d: %s'%(i,l) for i,l in enumerate(text.splitlines(),1)]]
(raw/'source-contracts.txt').write_text('\n'.join(out)+'\n')
comparison=[]
other=HOME/'AROS-base-raspi-aarch64-claude'; rev='8ccf1f68268d68287c432f438a67c98fde200d74'
for name in ['arch/aarch64-native/kernel/mmu.c','arch/aarch64-native/kernel/mapglobal.c','arch/aarch64-native/kernel/unmapglobal.c','arch/aarch64-native/kernel/kernel_startup.c','arch/aarch64-raspi/boot/mmu.c','rom/m68kemu/m68kemu_engine.h']:
    data=subprocess.check_output(['rtk','proxy','git','-C',str(other),'show',rev+':'+name]); digest=hashlib.sha256(data).hexdigest()
    comparison.append(dict(file=name,reported_baseline=rev,baseline_sha256=digest,selected_d963_sha256=sha(SOURCE/name),identical=digest==sha(SOURCE/name)))
(raw/'aarch64-source-comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
print('Source contracts and critical AArch64 baseline comparisons recorded')
