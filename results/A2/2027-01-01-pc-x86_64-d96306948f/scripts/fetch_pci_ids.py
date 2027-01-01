#!/usr/bin/env python3
"""Fetch a pinned public PCI ID database into the owned generated-input path."""
from common import *
import urllib.request
repository='https://github.com/pciutils/pciids.git'
result=subprocess.check_output(['rtk','proxy','git','ls-remote',repository,'refs/heads/master'],text=True)
revision=result.split()[0]; assert len(revision)==40 and all(c in '0123456789abcdef' for c in revision)
url=f'https://raw.githubusercontent.com/pciutils/pciids/{revision}/pci.ids'
dest=WORK/'build/bin/pc-x86_64-smp/gen/rom/hidds/pci/pci.ids'
assert not dest.is_symlink()
assert not dest.exists() or dest.stat().st_size==0,'Never replace an existing complete input'
with urllib.request.urlopen(url,timeout=60) as response: data=response.read(4000000)
assert 100000<len(data)<4000000
dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
print(json.dumps(dict(repository=repository,revision=revision,url=url,path=str(dest),bytes=len(data),sha256=sha(dest),header=data[:3500].decode(errors='replace')),indent=2))
