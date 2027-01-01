#!/usr/bin/env python3
"""One owned sparse snapshot of an existing native data volume, never boot original."""
from common import *
import shutil,os
guard()
source=Path.home()/'aros-crt/.work/pc/disk-k0.img'
refs=WORK/'references'; refs.mkdir(exist_ok=True); dest=refs/'pc-k0-prepared.img'
assert not dest.exists(),'Never overwrite an existing frozen volume'
before=sha(source); original=source.stat()
command('cp','--reflink=auto','--sparse=always',source,dest)
assert sha(dest)==before and sha(source)==before
environment=dict(os.environ,MTOOLS_SKIP_CHECK='1'); partition=str(dest)+'@@1M'
for path in sorted((WORK/'clients/C').iterdir()):
    if path.is_file(): command('mcopy','-oQ','-i',partition,path,'::/C/',env=environment)
startup=refs/'Startup-Sequence'
startup.write_text('FailAt 21\nStack 262144\nMakeDir RAM:T\nAssign T: RAM:T\nMakeDir RAM:ENV\nAssign ENV: RAM:ENV\nC:A2Native 5\nIf WARN\n C:A2PowerOff\nEndIf\nC:A2Native 30\nIf WARN\n C:A2PowerOff\nEndIf\nC:smpmmap\nC:A2PowerOff\n')
command('mcopy','-oQ','-i',partition,startup,'::/S/Startup-Sequence',env=environment)
assert sha(source)==before and source.stat().st_mtime_ns==original.st_mtime_ns
dest.chmod(0o444)
record=dict(utc=utc(),source=str(source),source_sha256=before,source_bytes=original.st_size,
    prepared_owned_path=str(dest),prepared_sha256=sha(dest),startup_sha256=sha(startup),
    status='existing experimental native FAT volume; not a qualified central reference; original unchanged',
    kernel_rule='Keep own d96306948f native kernel/BSP/base/FS/shell inputs; only the data volume is reused',
    programs={p.name:sha(p) for p in (WORK/'clients/C').iterdir() if p.is_file()})
(CAMPAIGN/'raw/existing-volume-manifest.json').write_text(public(json.dumps(record,indent=2))+'\n')
print(public(json.dumps(record,indent=2)))
