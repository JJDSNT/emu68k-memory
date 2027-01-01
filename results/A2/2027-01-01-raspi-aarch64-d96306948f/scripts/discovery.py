#!/usr/bin/env python3
from common import *
import shutil,platform
sdk=Path.home()/'aros-sdk'; candidate=sdk/'raspi-aarch64/2026-12-24-8ccf1f6826-gcc16.2'
def cmd(*args):
    p=subprocess.run(['rtk','proxy',*map(str,args)],capture_output=True,text=True)
    return dict(command=list(map(str,args)),exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
compilers=[candidate/'crosstools/aarch64-aros-gcc',candidate/'crosstools/aarch64-aros-g++']
data=dict(utc=utc(),source_revision=REVISION,host=platform.platform(),candidate_readme=(candidate/'README.md').read_text(),
    candidate_readme_sha256=sha(candidate/'README.md'),pair_json_exists=(candidate/'pair.json').exists(),
    reference_guest_exists=(candidate/'guest').exists(),current=(sdk/'raspi-aarch64/current').exists(),
    compiler_artifacts={str(p):sha(p) if p.exists() else 'NA' for p in compilers},
    tools={n:shutil.which(n) for n in ('qemu-system-aarch64','dtc','mkfs.vfat','mcopy','mformat')},
    commands=[cmd(compilers[0],'--version'),cmd(compilers[0],'-print-sysroot'),cmd('qemu-system-aarch64','--version'),cmd('qemu-system-aarch64','-machine','raspi3b,help')],
    rule='Other agents source/build/images remain unused. Hardware firmware is not fetched. No native memory result is claimed.')
print(json.dumps(data,indent=2))
