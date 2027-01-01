#!/usr/bin/env python3
"""Read-only preservation audit; optional local immutable-image verification."""
from common import *
import argparse,csv
p=argparse.ArgumentParser(); p.add_argument('--local-images',action='store_true'); a=p.parse_args()
def git(*args): return subprocess.check_output(['rtk','proxy','git','-C',str(ROOT),*args],text=True).strip()
assert git('rev-parse','HEAD:results/A1')=='94e8e780fdee04133216d6df7e8a8ab43677e528'
hosted=ROOT/'results/A2/2026-12-31-linux-x86_64-d96306948f'
assert not git('diff','c55ef31d60dfa6566e5462c30439e60600d39203','--',str(hosted))
verified={}
for campaign in [ROOT/'results/A1/2026-12-31-linux-x86_64-d96306948f',hosted]:
    count=0
    for line in (campaign/'CHECKSUMS.sha256').read_text().splitlines():
        expected,name=line.split('  ',1); assert sha(campaign/name)==expected,name; count+=1
    verified[str(campaign.relative_to(ROOT))]=count
for target in ['2027-01-01-pc-x86_64-d96306948f','2027-01-01-raspi-aarch64-d96306948f']:
    path=ROOT/'results/A2'/target
    alloc=list(csv.DictReader((path/'allocations.csv').open())); independent=list(csv.DictReader((path/'independent.csv').open()))
    assert len(alloc)==210 and len(independent)==35
    assert all(r['verdict']=='PASS' and r['before']==r['after'] and r['low_before']==r['low_after'] for r in alloc)
    assert all(r['verdict']=='PASS' and r['before']==r['after'] for r in independent)
    for name in ['PLAN.md','ENVIRONMENT.md','REPRODUCE.md','RESULTS.md','CAPABILITIES.md','DESIGN-COMPARISON.md','verdicts.csv','raw/README.md','patches/README.md']:
        assert (path/name).is_file(),name
images=[]
if a.local_images:
    for target,file in [('2027-01-01-pc-x86_64-d96306948f','existing-volume-manifest.json'),('2027-01-01-raspi-aarch64-d96306948f','existing-native-manifest.json')]:
        m=json.loads((ROOT/'results/A2'/target/'raw'/file).read_text())
        source=Path(m.get('source',m.get('source_image')).replace('$HOME',str(Path.home())))
        assert sha(source)==m['source_sha256']; images.append(dict(source=public(str(source)),unchanged_sha256=sha(source)))
print(json.dumps(dict(utc=utc(),A1_tree_preserved=True,hosted_unchanged=True,legacy_checksum_files_verified=verified,
    native_rows_verified='210 allocation + 35 independent lifetime rows per target',original_native_images=images),indent=2))
