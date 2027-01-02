"""Relink candidate C/C++ objects with the A1 explicit AROS module recipe."""
from pathlib import Path
import os,re,subprocess

here=Path(__file__).resolve().parent
root=here.parents[2]
work=root/'.work/a2-native-x86_64-codex'
aros=work/'build/bin/pc-x86_64-smp'
module=work/'source/rom/m68kemu'
objects=aros/'gen/rom/m68kemu/m68kemu'
dst=work/'r2/relinked-m68kemu.library'
recipe=(module/'mmakefile.src').read_text()
names=[]
for keyword in ('FILES','CXXFILES'):
    names.extend(re.search('M68KEMU_'+keyword+r' := \\\n(.*?)\n\n',recipe,re.S)[1].replace('\\','').split())
paths=[objects/'m68kemu_start.o',*(objects/(Path(n).name+'.o') for n in names),objects/'m68kemu_end.o']
assert all(p.is_file() for p in paths)
cmd=[work/'toolchain/x86_64-aros-g++','--sysroot='+str(aros/'AROS/Developer'),
     '-mcmodel=large','-nostartfiles','-static','-Wl,--no-gc-sections',*paths,
     '-Wl,--start-group','-lstdc++','-lposixc','-lstdcio','-lstdc','-lautoinit','-larossupport','-Wl,--end-group','-o',dst]
print(' '.join(map(str,cmd)).replace(str(Path.home()),'$HOME'),flush=True)
subprocess.run(['rtk','proxy',*map(str,cmd)],check=True,env=dict(os.environ,COLLECT_AROS_DEBUG='1'))
