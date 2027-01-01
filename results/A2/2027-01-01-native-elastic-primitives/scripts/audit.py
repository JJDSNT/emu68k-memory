"""Read-only integrity/coverage audit. --local additionally checks native inputs."""
from common import *
import argparse,csv,re
p=argparse.ArgumentParser(); p.add_argument('--local',action='store_true'); a=p.parse_args()
def git(*args): return subprocess.check_output(['rtk','proxy','git','-C',str(ROOT),*args],text=True).strip()
frozen=['results/A1','results/A2/2026-12-31-linux-x86_64-d96306948f','results/A2/2027-01-01-pc-x86_64-d96306948f','results/A2/2027-01-01-raspi-aarch64-d96306948f','results/A2/REVIEW.md']
assert not git('diff','d1ca48a9956244dcaaad334d27ddb9b349c2be53','--',*frozen)
assert git('rev-parse','HEAD:results/A1')=='94e8e780fdee04133216d6df7e8a8ab43677e528'
legacy={}
for directory in [ROOT/'results/A1/2026-12-31-linux-x86_64-d96306948f',*[ROOT/p for p in frozen[1:4]]]:
    count=0
    for line in (directory/'CHECKSUMS.sha256').read_text().splitlines():
        expected,name=line.split('  ',1); file=ROOT/name if name.startswith('results/') else directory/name
        assert sha(file)==expected,name; count+=1
    legacy[str(directory.relative_to(ROOT))]=count
for name in ['PLAN.md','ENVIRONMENT.md','RESULTS.md','REPRODUCE.md','CAPABILITIES.md','DESIGN-COMPARISON.md','MISSING-CAPABILITIES.md','verdicts.csv','raw/README.md','patches/README.md']:
    assert (CAMPAIGN/name).is_file(),name
for file in CAMPAIGN.rglob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',file.read_text()):
        if '://' not in link and not link.startswith('#'): assert (file.parent/link.split('#')[0]).exists(),(file,link)
for file in (CAMPAIGN/'scripts').glob('*.py'): compile(file.read_text(),str(file),'exec')
summary=json.loads((CAMPAIGN/'analysis.json').read_text())
assert len(summary['boots'])==8
for target in WORKS:
    t=summary['targets'][target]; assert t['cycles']==140 and t['jit_checks']==92 and t['distinct_physical_replacement_cycles']==35
local=[]
if a.local:
    inventory=json.loads((CAMPAIGN/'raw/inventory.json').read_text())
    for artifact in inventory['artifacts']:
        if artifact['present']:
            path=Path(artifact['path'].replace('$HOME',str(HOME))); assert sha(path)==artifact['sha256'],path
    for target in WORKS:
        work=WORKS[target]; prior=ROOT/'results/A2'/('2027-01-01-pc-x86_64-d96306948f' if target=='x86_64' else '2027-01-01-raspi-aarch64-d96306948f')
        m=json.loads((prior/'raw'/('existing-volume-manifest.json' if target=='x86_64' else 'existing-native-manifest.json')).read_text())
        original=Path(m.get('source',m.get('source_image')).replace('$HOME',str(HOME))); assert sha(original)==m['source_sha256']
        for suffix,volume in [('-volume.json','prepared.img'),('-replacement-volume.json','prepared-replacement.img')]:
            m2=json.loads((CAMPAIGN/'raw'/(target+suffix)).read_text()); assert sha(work/'elastic-primitives'/volume)==m2['prepared_sha256']
        local.append(dict(target=target,original_image_sha256=sha(original),prepared_bases_unchanged=True))
result=dict(utc=utc(),frozen_campaign_files_verified=legacy,A1_tree_preserved=True,old_reports_unchanged=True,
    native_inputs=local,extension_boots=8,extension_cycles=280,physical_replacements=70,jit_checks=184)
print(json.dumps(result,indent=2))
