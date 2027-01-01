#!/usr/bin/env python3
"""Read-only evidence checks, including A1 preservation and paired configuration."""
from common import *
import argparse,csv,subprocess
p=argparse.ArgumentParser(); p.add_argument('--before-checksums',action='store_true'); a=p.parse_args()
def command(*argv): return subprocess.check_output(['rtk','proxy',*map(str,argv)],text=True).strip()
tree=command('git','rev-parse','HEAD:results/A1')
assert tree=='94e8e780fdee04133216d6df7e8a8ab43677e528',tree
assert not command('git','diff','HEAD','--','results/A1')
a1=ROOT/'results/A1/2026-12-31-linux-x86_64-d96306948f'
subprocess.run(['rtk','proxy','sha256sum','--quiet','-c','CHECKSUMS.sha256'],cwd=a1,check=True)
print('A1 tree and read-only checksums PASS')
for name in ('PLAN.md','ENVIRONMENT.md','TIMING-PLAN.md','RESULTS.md','CAPABILITIES.md','DESIGN-COMPARISON.md','INTEGRATION.md','MEASUREMENTS.md','REPRODUCE.md','verdicts.csv','raw/README.md','patches/README.md'):
    assert (CAMPAIGN/name).is_file(),name
raw=CAMPAIGN/'raw'; stages=set(); runners=set(); count=0; placement={'baseline':[0,0],'candidate':[0,0]}
for pair in range(30):
    for arm in ('baseline','candidate'):
        name=f'timing-pair-{pair:02d}-{arm}'
        capture=json.loads((raw/(name+'.json')).read_text()); assert capture['exit_code']==0,name
        manifest=json.loads((raw/(name+'-manifest.txt')).read_text())
        stages.add(manifest['stage_key']); runners.add(manifest['runner_sha256'])
        assert manifest['provision_bytes']==805306368 and not manifest['rss_enabled'] and manifest['arm']==arm
        assert manifest['source_revision']==REVISION and manifest['image_revision']==IMAGE_REVISION
        assert json.loads((raw/(name+'-resident.txt')).read_text())==[]
        lifecycle=json.loads((raw/(name+'-lifecycle.txt')).read_text()); assert lifecycle['transport_complete'],name
        assert lifecycle['unmount_attempt_codes'][-1]==0,name
        text=(raw/(name+'-guest.txt')).read_text()
        assert 'backward=0' in text and 'clock_error=0' in text and 'A2_TIMING verdict=PASS' in text
        lines=[l for l in text.splitlines() if l.startswith('TIMING ')]; assert len(lines)==9
        for l in lines:
            r=dict(t.split('=',1) for t in l.split()[1:]); assert r['verdict']=='PASS' and r['rc']==r['expected'] and r['engine']=='0' and r['alive']=='1'
            assert r['before_free']==r['after_free'] and r['before_low']==r['after_low'],name
            base,end=int(r['base'],16),int(r['end'],16); assert end-base==33554432
            placement[arm][0]+=end<=2**31; placement[arm][1]+=base>=2**32; count+=1
assert len(stages)==1 and len(runners)==1,(stages,runners)
for name,expected in (('timing-observations.csv',540),('timing-summary.csv',15),('demand-observations.csv',400),('demand-summary.csv',8),('clipboard-summary.csv',30)):
    assert len(list(csv.DictReader((CAMPAIGN/name).open())))==expected,name
assert count==540
for arm in ('baseline','candidate'):
    text=(raw/('clipboard-'+arm+'-guest.txt')).read_text()
    assert text.count('CLIP_NATIVE_FINAL ')==5 and text.count('CLIP_GUEST_FINAL ')==10
    assert text.count('bytes_checked=40 equivalent=1')==5 and text.count('bytes_checked=0 equivalent=0')==10
    assert 'A2_DEMAND verdict=PASS' in (raw/('demand-'+arm+'-guest.txt')).read_text()
assert json.loads((raw/'020-demand-candidate.json').read_text())['exit_code']==1
assert json.loads((raw/'demand-candidate-recovery.json').read_text())['bootstrap_exit_code']=='NA'
assert not (raw/'demand-candidate-lifecycle.txt').exists()
print('A2 observations/configuration/failures PASS',count,'timing rows; placements',placement)
if not a.before_checksums:
    subprocess.run(['rtk','proxy','sha256sum','--quiet','-c','CHECKSUMS.sha256'],cwd=CAMPAIGN,check=True)
    print('A2 artifact checksums PASS')
