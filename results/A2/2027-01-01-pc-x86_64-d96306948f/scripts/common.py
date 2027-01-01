from pathlib import Path
from datetime import datetime,timezone
import hashlib,subprocess,json
CAMPAIGN=Path(__file__).resolve().parent.parent
ROOT=Path(__file__).resolve().parents[4]
WORK=ROOT/'.work/a2-native-x86_64-codex'
SOURCE=ROOT/'.work/a1-codex/source'
REVISION='d96306948f915be86de7628784408d8e57e6074c'
PAIR=Path.home()/'aros-sdk/hosted-x86_64/2026-12-22-d02e9b6ff6-gcc10.5'
def utc(): return datetime.now(timezone.utc).isoformat()
def public(s): return s.replace(str(Path.home()),'$HOME')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def command(*args,**kwargs):
    print('COMMAND',public(json.dumps(list(map(str,args)))),flush=True)
    return subprocess.run(['rtk','proxy',*map(str,args)],check=True,**kwargs)
def guard():
    assert (Path.home()/'aros-sdk/hosted-x86_64/current').resolve()==PAIR
    command('bash',Path.home()/'aros-sdk/tools/disk-check.sh',WORK,10)
    avail=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))*1024
    assert avail>=1073741824,avail
    assert subprocess.check_output(['rtk','proxy','git','-C',str(SOURCE),'rev-parse','HEAD'],text=True).strip()==REVISION
    command('git','-C',SOURCE,'diff','--exit-code')
