#!/usr/bin/env python3
from common import *
import fcntl,shutil,os,argparse
p=argparse.ArgumentParser(); p.add_argument('--closed',action='store_true'); a=p.parse_args()
sdk=Path.home()/'aros-sdk'; path=sdk/'WORKSPACES.md'
state='closed; no running VM' if a.closed else 'active bounded standalone pc-x86_64 SMP build/qualification'
row=f'| codex | `{WORK}` (build, ports cache, isolated native test image/runs) | emu68k-memory A2 native; {state}; source d96306948f at A1 snapshot read-only, central compiler read-only; 10 GiB budget, no network/TAP/fixed ports | after native A2 review |\n'
with (sdk/'.git/workspaces.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX); old=path.read_text(); lines=old.splitlines(True)
    matches=[i for i,l in enumerate(lines) if str(WORK) in l]
    if matches:
        assert len(matches)==1 and lines[matches[0]].startswith('| codex |')
        lines[matches[0]]=row; new=''.join(lines)
    else: new=old.replace('## Host resources in use',row+'\n## Host resources in use',1)
    if new!=old:
        shutil.copy2(path,sdk/'WORKSPACES.md.bak'); temp=sdk/'WORKSPACES.md.a2-native.tmp'; temp.write_text(new); os.replace(temp,path)
print('Registered only owned native A2 workspace')
