#!/usr/bin/env python3
"""Publish scoped acceptance verdicts; unavailable capabilities are explicit."""
from common import CAMPAIGN
import csv
def readcsv(name): return list(csv.DictReader((CAMPAIGN/name).open()))
out=[]
def row(target,contract,n,verdict,evidence,availability='AVAILABLE',limitation=''):
    out.append(dict(target=target,contract=contract,n=n,independence_unit='see evidence',verdict=verdict,availability=availability,evidence=evidence,limitation=limitation))
for r in readcsv('capability.csv'):
    row('hosted-x86_64',r['contract'],r['n'],'PASS' if r['n']==r['passes'] else 'FAIL','raw/capability-repeat-guest.txt',limitation='Repeated cycles in one boot; ordinary allocation only')
for contract in ('separate_stable_reservation','incremental_accounted_common_view','selective_common_view_reclaim','reserved_address_reestablish'):
    row('hosted-x86_64',contract,0,'NOT RUN','CAPABILITIES.md','UNAVAILABLE','No supported combined ownership/accounting contract established in selected path')
row('hosted-x86_64','distinct_page_statistics',1,'NOT RUN','raw/capability-repeat-guest.txt','UNAVAILABLE','Query returned FALSE with untouched sentinels; counters NA')
for target in ('hosted-aarch64','native-x86_64','native-aarch64'):
    row(target,'reservation_backing_view_reclaim_accounting',0,'BLOCKED','CAPABILITIES.md','ENVIRONMENT BLOCKED','No suitable qualified runtime; source inspection is not runtime evidence')
for r in readcsv('timing-summary.csv'):
    row('hosted-x86_64',f"timing_{r['workload']}_{r['phase']}",30,r['verdict'],'timing-summary.csv',limitation=f"Pointwise paired-bootstrap gate, margin={r['margin']}; interpreter microfixtures only")
for r in readcsv('demand-summary.csv'):
    row('hosted-x86_64',f"demand_{r['arm']}_{r['name']}",5,'PASS','demand-summary.csv',limitation='Synthetic class; observer overhead; candidate boot cleanup failed after completed guest PASS')
clip=readcsv('clipboard-summary.csv')
for arm in ('baseline','candidate'):
    for mode in ('native-sync','clip-sync','clip-async'):
        rr=[r for r in clip if r['arm']==arm and r['mode']==mode]
        row('hosted-x86_64',f'clipboard_{arm}_{mode}',len(rr),'PASS' if all(r['verdict']=='PASS' for r in rr) else 'FAIL','INTEGRATION.md',limitation='Guest byte equality not performed on failed read; unit1 only')
for contract in ('standalone_active_JIT','matching_Kaffeine_chipset','graphics_integration','AArch64_runtime','big_endian_runtime','representative_real_app_demand'):
    row('selected/unavailable environments',contract,0,'BLOCKED','RESULTS.md','ENVIRONMENT BLOCKED','Prerequisite missing; no new infrastructure or external proprietary workload')
row('hosted-x86_64','P1_overall',30,'INCONCLUSIVE','RESULTS.md',limitation='Scoped interpreter evidence; clipboard and unqualified integration/target coverage remain; no elasticity result')
with (CAMPAIGN/'verdicts.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n'); writer.writeheader(); writer.writerows(out)
print('VERDICTS',len(out),'rows; scoped per target/contract')
