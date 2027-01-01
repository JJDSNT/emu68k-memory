#!/usr/bin/env python3
from common import *
import sys
name=sys.argv[1]; assert Path(name).name==name
source=Path.home()/'aros-sdk/ports-sources'/name; assert source.is_file()
dest=WORK/'ports-sources'/name
if dest.exists():
    if dest.stat().st_size==0: dest.unlink()
    else: assert sha(dest)==sha(source); print('Existing identical input',name,sha(dest)); raise SystemExit(0)
dest.symlink_to(source)
print(json.dumps(dict(name=name,source=str(source),size=source.stat().st_size,sha256=sha(source),use='read-only existing shared build input')))
