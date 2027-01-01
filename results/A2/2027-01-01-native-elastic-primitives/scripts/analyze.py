from common import *
import re,csv,statistics,collections
all_rows=[]; all_snapshots=[]; flags=[]; big=[]; boots=[]; replacements=[]
for target in WORKS:
    for run in ['primary','replica1','replica2','replacement']:
        path=CAMPAIGN/'raw'/(target+'-'+run+'-serial.txt'); text=path.read_text()
        rows=[]; snapshots={}; arch=[]; hz={}
        for line in text.splitlines():
            fields=dict(re.findall(r'(\w+)=([^\s]+)',line))
            if 'A2_ELASTIC_BEGIN ' in line:
                hz[int(fields['repeats'])]=int(fields['hz'])
                assert fields['window_ownership']=='PHYSICALLY_CHARGED'
                assert int(fields['cpus'])==({'x86_64':2,'aarch64':4}[target])
            if 'E_ARCH ' in line: arch.append(fields)
            if 'E_SNAPSHOT ' in line:
                key=(int(fields['stage']),int(fields['rep']),fields['phase']); assert key not in snapshots
                snapshots[key]=fields; all_snapshots.append(dict(target=target,run=run,**fields))
            if 'E_RESULT ' in line: rows.append(dict(target=target,run=run,**fields))
            if 'E_REPLACEMENT ' in line:
                assert fields['distinct']==fields['alias_isolated']=='1'
                assert int(fields['old_b'],16)==int(fields['witness'],16)!=int(fields['new_b'],16)
                replacements.append(dict(target=target,run=run,**fields))
            if 'E_FLAG ' in line:
                assert fields['allocated']==fields['bytes']=='1' and fields['verdict']=='PASS'
                assert fields['charge']=='65536' and fields['free_before']==fields['free_after'] and fields['low_before']==fields['low_after']
                flags.append(dict(target=target,run=run,**fields))
            if 'E_4G ' in line:
                assert fields['request_bytes']=='4294967296' and int(fields['native_total'])<2**32
                assert fields['returned']==fields['charge']=='0' and fields['recovery']=='1'
                big.append(dict(target=target,run=run,**fields))
        assert len(rows)==35 and len(snapshots)==35*(13 if run=='replacement' else 12) and len(arch)==2
        assert {(int(r['stage']),int(r['rep'])) for r in rows}=={(c,i) for c in (5,30) for i in range(c)}
        assert text.count('A2_ELASTIC_COMPLETE repeats=5 verdict=PASS')==text.count('A2_ELASTIC_COMPLETE repeats=30 verdict=PASS')==1
        assert 'm68kjitprobe: 23 checks, 0 failures' in text and 'FAIL:' not in text
        stats=re.search(r'blocks (\d+), instructions translated (\d+), runs (\d+), invalidations (\d+), code bytes (\d+), retired (\d+)',text)
        assert stats and all(int(v)>0 for v in stats.groups())
        span=dict(re.findall(r'(\w+)=([^\s]+)',next(l for l in text.splitlines() if 'A2_JIT_SPAN ' in l)))
        base=int(span['base'],16); end=int(span['end'],16); assert end-base==65536
        if target=='x86_64': assert base>=2**32 and all(a['active_va_bits']=='48' for a in arch)
        else: assert end<2**32 and all(a['va_bits']=='39' and a['current_el']=='1' and a['tg0']=='0' for a in arch)
        retained=[]
        for row in rows:
            stage=int(row['stage']); rep=int(row['rep']); n=lambda p:int(snapshots[(stage,rep,p)]['free'])
            assert row['verdict']=='PASS' and all(row[k]=='1' for k in ['gate','paired','crossed','unmapped','rebacked','stable','restored'])
            assert n('before')-n('window')==24576
            assert n('warm')-n('donors')==24576
            assert n('donors')==n('mapped_a')==n('mapped_b')==n('unmapped_b')
            assert n('freed_b')-n('unmapped_b')==int(row['freed_delta'])==12288
            if run=='replacement':
                assert n('freed_b')-n('reuse')==n('reuse')-n('new_b')==12288
                assert row['phys_b1']!=row['phys_b2']
            else: assert n('freed_b')-n('new_b')==12288
            assert n('new_b')==n('rebacked')==n('restored')
            assert n('end')-n('restored')==(61440 if run=='replacement' else 49152)
            delta=n('before')-n('end'); assert delta==int(row['final_retained'])==int(row['warm_retained'])
            assert delta==(8192 if stage==5 and rep==0 else 0); retained.append(delta)
            w=int(row['window'],16); a=int(row['phys_a'],16); b=int(row['phys_b1'],16)
            assert len({w,a,b})==3 and abs(a-b)>=4096*2
            if target=='x86_64':
                assert min(w,a,b,int(row['phys_b2'],16))>=2**32
                assert all(int(v['low'])==int(snapshots[(stage,rep,'before')]['low']) for (c,i,_),v in snapshots.items() if c==stage and i==rep)
            else:
                assert all(v['low']==v['free'] for (c,i,_),v in snapshots.items() if c==stage and i==rep)
            assert int(row['translation'],16)==w and row['translation_matches']=='0'
            row['map_us']=int(row['map_ticks'])*1e6/hz[stage]
            row['unmap_us']=int(row['unmap_ticks'])*1e6/hz[stage]
            row['reback_us']=int(row['reback_ticks'])*1e6/hz[stage]
            all_rows.append(row)
        boots.append(dict(target=target,run=run,cycles=len(rows),first_retained_bytes=retained[0],later_retained_bytes=sum(retained[1:]),
            active_va_bits=48 if target=='x86_64' else 39,jit_base=span['base'],jit_end=span['end'],jit_checks=23,
            jit_stats=dict(zip(['blocks','translated_instructions','runs','invalidations','code_bytes','retired'],map(int,stats.groups()))),
            final_code_bytes=2097152,serial_sha256=sha(path)))
assert len(replacements)==70
for name,data in [('cycles',all_rows),('snapshots',all_snapshots),('flags',flags),('four-gib',big),('replacement',replacements),('boots',boots)]:
    if name=='boots': continue
    with (CAMPAIGN/(name+'.csv')).open('w') as out:
        writer=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n'); writer.writeheader(); writer.writerows(data)
summary=dict(schema='a2-elastic-primitives-analysis-v1',boots=boots,targets={})
for target in WORKS:
    rows=[r for r in all_rows if r['target']==target]
    summary['targets'][target]=dict(independent_boots=4,cycles=len(rows),distinct_physical_replacement_cycles=35,same_physical_reuse_cycles=sum(r['phys_b1']==r['phys_b2'] for r in rows),flag_checks=sum(r['target']==target for r in flags),four_gib_attempts=sum(r['target']==target for r in big),
        backing_release_bytes_each=12288,first_mapping_retained_bytes_each_boot=8192,later_cycle_drift_bytes=0,jit_checks=92,
        alias_translation_matches=0,operation_us_descriptive_TCG={k:dict(median=statistics.median(float(r[k]) for r in rows),minimum=min(float(r[k]) for r in rows),maximum=max(float(r[k]) for r in rows)) for k in ['map_us','unmap_us','reback_us']})
(CAMPAIGN/'analysis.json').write_text(json.dumps(summary,indent=2)+'\n'); print(json.dumps(summary['targets'],indent=2))
