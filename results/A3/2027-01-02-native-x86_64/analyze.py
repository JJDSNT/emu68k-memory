"""Recompute stage gates and descriptive timings from the native logs."""
from pathlib import Path
from statistics import median
import json
import re

directory = Path(__file__).resolve().parent
raw = directory / 'raw'
boots = {}
for arm in ('baseline', 'candidate'):
    for idx in range(1,4):
        name=f'{arm}-{idx}'
        serial=(raw/f'{name}-serial.log.txt').read_text()
        stages={}
        samples=[]
        events={}
        for line in serial.splitlines():
            if 'A3 ' not in line: continue
            kind, _, payload = line.split('A3 ',1)[1].partition(' ')
            if kind=='CHECK':
                label,status=payload.split()
                stage=label.split('-')[0]
                stats=stages.setdefault(stage,{'PASS':0,'FAIL':0})
                stats[status]+=1
            if kind=='ORD':
                samples.append(dict((k,int(v)) for k,v in re.findall(r'(\w+)=(\d+)',payload)))
            if kind in ('BEGIN','INFO','RESERVE','BACKING','END','CHURN','TASK','DONE'):
                events[kind]={k:([int(i) for i in v.split(',')] if ',' in v else int(v))
                              for k,v in re.findall(r'(\w+)=([\d,]+)',payload)}
        assert events['BEGIN']['cpus']==2 and events['BEGIN']['hz']>0
        assert events['DONE']['failures']==0 and len(samples)==18
        assert [s['sample'] for s in samples]==list(range(18))
        assert all(s['n']==256 and s['bad']==0 and s['before']==s['after']
                   and s['largest_before']==s['largest_after'] for s in samples)
        if arm=='candidate':
            assert stages.keys()=={'A3.1','A3.2','A3.3','A3.4'}
            assert all(s['FAIL']==0 for s in stages.values())
            reserve=events['RESERVE']; backing=events['BACKING']; end=events['END']; churn=events['CHURN']
            assert reserve['capacities']==[8192,67108864,2147483648]
            assert reserve['before']==reserve['after']
            assert backing['cold']-backing['warm']==8192 and backing['decommit']==backing['cold']
            assert end['after']==backing['cold']+8192
            assert end['before']-end['after']==end['retained']
            assert churn['n']==30 and churn['before']==churn['after']
        hz=events['BEGIN']['hz']
        boots[name]={'stages':stages,'events':events,
                     'ordinary_calls':sum(s['n'] for s in samples),
                     'ordinary_us_per_pair_median':median(s['ticks']*1e6/hz/s['n'] for s in samples),
                     'ordinary_pre_us_per_pair_median':median(s['ticks']*1e6/hz/s['n'] for s in samples[:9]),
                     'ordinary_post_us_per_pair_median':median(s['ticks']*1e6/hz/s['n'] for s in samples[9:]),
                     'ordinary_largest_bytes_pre':samples[0]['largest_before'],
                     'ordinary_largest_bytes_post':samples[-1]['largest_after']}
for idx in range(1,4):
    base=boots[f'baseline-{idx}']['ordinary_us_per_pair_median']
    cand=boots[f'candidate-{idx}']
    cand['paired_change_pct']=(cand['ordinary_us_per_pair_median']/base-1)*100
(directory/'analysis.json').write_text(json.dumps(boots,indent=2)+'\n')
for name,b in boots.items():
    print(name,b['ordinary_us_per_pair_median'],b.get('paired_change_pct'),b['stages'])
