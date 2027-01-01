from common import *
import fcntl,shutil,argparse
p=argparse.ArgumentParser(); p.add_argument('--closed',action='store_true'); a=p.parse_args()
path=HOME/'aros-sdk/WORKSPACES.md'
with (HOME/'aros-sdk/.git/workspaces.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX); old=path.read_text(); lines=old.splitlines(True)
    for target,work in WORKS.items():
        matches=[i for i,l in enumerate(lines) if str(work) in l]; assert len(matches)==1
        i=matches[0]; assert lines[i].startswith('| codex |')
        state='closed; no VM' if a.closed else 'active A2 elastic-primitives research; existing native inputs'
        lines[i]=f'| codex | `{work}` (existing native artifacts; own elastic-primitives compiler outputs and COWs) | emu68k-memory A2; {target}; {state}; no OS/toolchain build or R2; new phase compiler600s,4boots x300s,10GiB whole workspace; no TAP/fixed ports; old evidence frozen | after A2 review |\n'
    new=''.join(lines)
    shutil.copy2(path,path.with_name('WORKSPACES.md.bak')); temp=path.with_name('WORKSPACES.md.elastic.tmp'); temp.write_text(new); os.replace(temp,path)
print('Only both owned native rows updated under lock')
