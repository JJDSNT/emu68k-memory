#!/usr/bin/env python3
"""Independent accounting audit for the exact experimental AArch64 control."""
from common import *
import re,csv,collections
raw=CAMPAIGN/'raw/native-control-serial.txt'; text=raw.read_text()
allocations=[]; independent=[]; clocks=[]; stage=None
for line in text.splitlines():
    fields=dict(re.findall(r'(\w+)=([^\s]+)',line))
    if 'A2_NATIVE_BEGIN ' in line:
        stage=int(fields['repeats']); assert fields['runtime']=='standalone'
        assert fields['os_source']=='reported_8ccf1f6826' and int(fields['cpu_count'])==4
    if 'NATIVE_CLOCK ' in line:
        clocks.append(fields); assert int(fields['backward'])==0
    if 'NATIVE_ALLOC ' in line:
        row=dict(fields,cycles=stage); n=lambda key:int(row[key])
        assert row['verdict']=='PASS' and n('clear')==n('markers')==n('accounting')==n('charged')==1
        assert n('before')==n('after') and n('low_before')==n('low_after')
        assert n('before')-n('allocated_free')==n('charge')==n('size')
        assert int(row['end'],16)-int(row['base'],16)==n('size')
        assert n('flags') in (0,4096)
        if n('flags')==4096: assert int(row['end'],16)<=2**31
        allocations.append(row)
    if 'NATIVE_INDEPENDENT ' in line:
        assert fields['verdict']=='PASS' and fields['remaining_live']==fields['accounting']=='1'
        assert fields['before']==fields['after']; independent.append(dict(fields,cycles=stage))
counts=collections.Counter((r['cycles'],int(r['size']),int(r['flags'])) for r in allocations)
assert dict(counts)=={(c,s,f):c for c in (5,30) for s in (4096,65536,1048576) for f in (0,4096)}
assert len(independent)==35 and len(clocks)==2 and text.count('A2_NATIVE_COMPLETE verdict=PASS')==2
assert text.count('NATIVE_PAGE_STAT available=0')==2
for name,rows in [('allocations',allocations),('independent',independent)]:
    with (CAMPAIGN/(name+'.csv')).open('w') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator=chr(10)); writer.writeheader(); writer.writerows(rows)
result=dict(schema='a2-native-analysis-v1',raw_sha256=sha(raw),allocation_checks=len(allocations),independent_checks=len(independent),
    actual_above_4g=sum(int(r['base'],16)>=2**32 for r in allocations),actual_31bit=sum(int(r['flags'])==4096 for r in allocations),
    allocation_recovery_drift_bytes=0,clock_calibrations=clocks,source_scope='exact experimental control hashes; baseline reported 8ccf1f6826, source correspondence unqualified',
    mapping='NOT RUN',reservation='NOT RUN: supported independent ownership unestablished',page_budget='NA: generic page-size query unavailable',
    independence='one standalone boot, 5 pilot + 30 repeated cycles; no hardware/performance qualification')
(CAMPAIGN/'analysis.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
