#!/usr/bin/env python3
"""Read-only closeout inventory, with no regeneration of A1 artifacts."""
from common import *
import os,subprocess
def cmd(*argv):
    r=subprocess.run(['rtk','proxy',*map(str,argv)],capture_output=True,text=True)
    return dict(command=list(map(str,argv)),exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr)
pair_check(); disk()
a1=ROOT/'results/A1/2026-12-31-linux-x86_64-d96306948f'
preserve=cmd('git','rev-parse','HEAD:results/A1')
assert preserve['stdout'].strip()=='94e8e780fdee04133216d6df7e8a8ab43677e528'
assert not cmd('git','diff','HEAD','--','results/A1')['stdout']
subprocess.run(['rtk','proxy','sha256sum','--quiet','-c','CHECKSUMS.sha256'],cwd=a1,check=True)
processes=[]
for path in Path('/proc').glob('[0-9]*/comm'):
    try:
        if path.read_text().strip()!='AROSBootstrap': continue
        command=(path.parent/'cmdline').read_bytes()
        if str(WORK).encode() in command: processes.append(int(path.parent.name))
    except OSError: pass
registry=Path.home()/'aros-sdk/WORKSPACES.md'
print(json.dumps(dict(timestamp_utc=utc(),a1_tree=preserve['stdout'].strip(),a1_checksums='PASS',
    host_memory=[line for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemTotal:','MemAvailable:','SwapFree:'))],
    source_diff=cmd('git','-C',SOURCE,'diff','--exit-code'),research_git=cmd('git','log','-5','--format=%H %s'),
    workspace_usage=cmd('du','-sb',WORK),owned_AROSBootstrap_pids=processes,
    registry_rows=[line for line in registry.read_text().splitlines() if str(WORK) in line],
    qualified_pair=str(PAIR),kernel_sha256=sha(PAIR/'guest/boot/linux/kernel'),bootstrap_sha256=sha(PAIR/'guest/boot/linux/AROSBootstrap'),
    stop='A2 evidence/review only; no R2/upstream implementation'),indent=2))
assert not processes
