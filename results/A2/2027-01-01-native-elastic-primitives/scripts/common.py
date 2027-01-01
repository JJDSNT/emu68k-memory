from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib,os
CAMPAIGN=Path(__file__).resolve().parent.parent
ROOT=Path(__file__).resolve().parents[4]
SOURCE=ROOT/'.work/a2-native-x86_64-codex/source'
REVISION='d96306948f915be86de7628784408d8e57e6074c'
HOME=Path.home()
WORKS={t:ROOT/('.work/a2-native-'+t+'-codex') for t in ['x86_64','aarch64']}
def utc(): return datetime.now(timezone.utc).isoformat()
def public(s): return s.replace(str(HOME),'$HOME')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def command(*args,**kw):
    print('COMMAND',public(json.dumps(list(map(str,args)))),flush=True)
    return subprocess.run(['rtk','proxy',*map(str,args)],check=True,**kw)
def guard(t):
    command('bash',HOME/'aros-sdk/tools/disk-check.sh',WORKS[t],10)
    avail=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))*1024
    assert avail>=1073741824
    assert subprocess.check_output(['rtk','proxy','git','-C',str(SOURCE),'rev-parse','HEAD'],text=True).strip()==REVISION
    command('git','-C',SOURCE,'diff','--exit-code')
