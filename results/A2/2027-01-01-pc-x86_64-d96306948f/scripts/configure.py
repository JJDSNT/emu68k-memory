#!/usr/bin/env python3
from common import *
guard()
build=WORK/'build'; build.mkdir(exist_ok=True)
cache=WORK/'ports-sources'; cache.mkdir(exist_ok=True)
# Reuse only immutable archive inputs; downloaded missing sources stay owned.
for p in (Path.home()/'aros-sdk/ports-sources').iterdir():
    if p.is_file() and not p.name.startswith('.') and any(p.name.endswith(ext) for ext in ('.gz','.xz','.bz2','.zip','.lzma','.zst')):
        dest=cache/p.name
        if not dest.exists(): dest.symlink_to(p)
args=[SOURCE/'configure','--target=pc-x86_64','--enable-target-variant=smp','--with-aros-toolchain=yes',
      '--with-aros-toolchain-install='+str(WORK/'toolchain'),'--disable-crosstools','--with-portssources='+str(cache),'--with-serial-debug=yes']
# configure generates a target-specific uname into its tool prefix. Never let
# that destination be the immutable qualified pair. Only this generated file
# is local; compiler/lib/include paths are links to the same read-only inputs.
view=WORK/'toolchain'; view.mkdir(exist_ok=True)
for p in (PAIR/'crosstools').iterdir():
    if p.name=='x86_64-aros-uname': continue
    dest=view/p.name
    if not dest.exists(): dest.symlink_to(p)
command(*args,cwd=build)
