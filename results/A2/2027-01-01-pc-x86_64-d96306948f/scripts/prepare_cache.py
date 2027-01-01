#!/usr/bin/env python3
from common import *
base=Path.home()/'aros-sdk/ports-sources'; cache=WORK/'ports-sources'; files=[]
for source in sorted(base.rglob('*')):
    if not source.is_file() or not (source.name=='UnicodeData.txt' or any(source.name.endswith(ext) for ext in ('.gz','.xz','.bz2','.zip','.lzma','.zst'))): continue
    relative=source.relative_to(base); dest=cache/relative; dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists(): assert sha(dest)==sha(source)
    else: dest.symlink_to(source)
    files.append(dict(path=str(relative),size=source.stat().st_size,sha256=sha(source)))
print(json.dumps(dict(use='read-only archive links; missing downloads remain in owned cache',files=files),indent=2))
