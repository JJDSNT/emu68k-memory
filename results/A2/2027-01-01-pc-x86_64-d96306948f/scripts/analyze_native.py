#!/usr/bin/env python3
"""Audit native observations independently of the observer's PASS strings."""
from common import *
import re,csv,collections
raw=CAMPAIGN/'raw/native-existing-volume-serial.txt'
text=raw.read_text(); allocations=[]; independent=[]; stage=None; clocks=[]
for line in text.splitlines():
    fields=dict(re.findall(r'(\w+)=([^\s]+)',line))
    if 'A2_NATIVE_BEGIN ' in line:
        stage=int(fields['repeats']); assert fields['runtime']=='standalone'
        assert int(fields['cpu_count'])==2
    if 'NATIVE_CLOCK ' in line:
        clocks.append(fields); assert int(fields['backward'])==0
    if 'NATIVE_ALLOC ' in line:
        row=dict(fields,cycles=stage); n=lambda key:int(row[key])
        assert row['verdict']=='PASS' and n('clear')==n('markers')==n('accounting')==n('charged')==1
        assert n('before')==n('after') and n('low_before')==n('low_after')
        assert n('before')-n('allocated_free')==n('charge')==n('size')
        assert int(row['end'],16)-int(row['base'],16)==n('size')
        if n('flags')==0:
            assert int(row['base'],16)>=2**32 and n('low_before')==n('low_allocated')
        else:
            assert n('flags')==4096 and int(row['end'],16)<=2**31
            assert n('low_before')-n('low_allocated')==n('size')
        allocations.append(row)
    if 'NATIVE_INDEPENDENT ' in line:
        assert fields['verdict']=='PASS' and fields['remaining_live']==fields['accounting']=='1'
        assert fields['before']==fields['after']; independent.append(dict(fields,cycles=stage))
expected={(cycles,size,flag):cycles for cycles in (5,30) for size in (4096,65536,1048576) for flag in (0,4096)}
counts=collections.Counter((r['cycles'],int(r['size']),int(r['flags'])) for r in allocations)
assert dict(counts)==expected and len(independent)==35
assert len(clocks)==2 and text.count('A2_NATIVE_COMPLETE verdict=PASS')==2
assert text.count('NATIVE_PAGE_STAT available=0')==2
assert '[smpmmap] start: cpus=2' in text and '[smpmmap] DONE: 2 PASS, 0 FAIL, 0 INVALID' in text
workers=re.findall(r'worker 0: (\d+) maps, (\d+) errors; worker 1: (\d+) maps, (\d+) errors',text)
assert workers==[('3200','0','3200','0')]*2
assert 'phase 1: OK (20000 reader sweeps)' in text
for name,rows in [('allocations',allocations),('independent',independent)]:
    with (CAMPAIGN/(name+'.csv')).open('w') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator=chr(10)); writer.writeheader(); writer.writerows(rows)
result=dict(schema='a2-native-analysis-v1',raw_sha256=sha(raw),allocation_checks=len(allocations),independent_checks=len(independent),
    actual_any_above_4g=sum(int(r['flags'])==0 for r in allocations),actual_31bit=sum(int(r['flags'])==4096 for r in allocations),
    allocation_recovery_drift_bytes=0,clock_calibrations=clocks,smp_worker_maps=12800,smp_worker_errors=0,
    reservation='NOT RUN: supported independent ownership unestablished',page_budget='NA: generic page-size query unavailable',
    mapping_accounting='NA: original smpmmap does not snapshot budget counters',
    independence='one successful standalone boot, 5 pilot + 30 repeated cycles; no hardware/performance qualification')
(CAMPAIGN/'analysis.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
