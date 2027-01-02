"""Validate the three-arm capture and summarize the measured counters."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median

here = Path(__file__).resolve().parent
raw = here/'raw'


def load(name):
    return json.loads((raw/(name+'.json')).read_text())


def bounds(samples):
    return [round(value, 3) for value in (min(samples), median(samples), max(samples))]


fixture = load('fixture')
previous = json.loads((here.parent/'2027-01-02-native-x86_64-robustness/raw/fixture.json').read_text())
assert fixture['a34_kernel_sha256'] == previous['candidate_kernel_sha256']
assert fixture['native_base_sha256'] == previous['native_base_sha256']
assert fixture['probe_source_sha256'] == sha256((here/'probe.c').read_bytes()).hexdigest()
control = load('baseline-1-manifest')['modules']
old_manifest = here.parent/'2027-01-02-native-x86_64-robustness/raw/baseline-1-manifest.json'
assert control == json.loads(old_manifest.read_text())['modules']
runs = {}
summary = {}
for arm in ('baseline', 'a34', 'a35'):
    arm_runs = []
    for i in range(1, 4):
        name = f'{arm}-{i}'
        manifest = load(name+'-manifest')
        lifecycle = load(name+'-lifecycle')
        expected_modules = dict(control)
        if arm != 'baseline':
            expected_modules['kernel'] = fixture['a34_kernel_sha256' if arm == 'a34' else 'candidate_kernel_sha256']
        assert manifest['arm'] == arm and manifest['modules'] == expected_modules, name
        assert manifest['base'] == fixture[arm] and lifecycle['base_unchanged'], name
        assert lifecycle['stop'] == 'marker' and lifecycle['seconds'] < 300, name

        log = (raw/(name+'-serial.log.txt')).read_text()
        rows = defaultdict(list)
        for kind, fields in re.findall(r'A35 (\w+) (.*)', log):
            rows[kind].append({k: int(v) for k, v in re.findall(r'(\w+)=(-?\d+)', fields)})
        assert rows['DONE'] == [{'failures': 0}], name
        checks = re.findall(r'A35 CHECK (.*) (PASS|FAIL)', log)
        expected_checks = {'baseline': 3, 'a34': 21, 'a35': 28}
        assert len(checks) == expected_checks[arm] and all(c[1] == 'PASS' for c in checks), (name, checks)
        begin, = rows['BEGIN']
        assert begin['mode'] == (2 if arm == 'baseline' else 1) and begin['cpus'] == 2 and begin['hz'] > 0, name
        groups = {r['group']: r for r in rows['ORD']}
        assert len(rows['ORD']) == len(groups) == 19 and set(groups) == {*range(18), 20}, name
        for group in groups.values():
            assert group['n'] == 256 and group['bad'] == 0, name
            assert group['free_before'] == group['free_after'], name
            assert group['largest_before'] == group['largest_after'], name
        mixed, = rows['MIX_END']
        assert mixed['want'] == mixed['got'] == 440 and mixed['bad'] == 0, name
        assert mixed['free_before'] == mixed['free_after'], name
        assert mixed['largest_before'] == mixed['largest_after'], name
        assert [r['wave'] for r in rows['MIX']] == list(range(20)), name
        press, = rows['PRESS']
        assert press['held'] == 48 and press['native_before'] - press['native_pressure'] == 192 * 2**20, name
        assert press['native_before'] == press['native_after'] and press['largest_before'] == press['largest_after'], name

        def ms(ticks):
            return ticks * 1000 / begin['hz']

        run = {
            'early_ms_per_batch': median(ms(groups[g]['ticks']) for g in range(9)),
            'late_ms_per_batch': median(ms(groups[g]['ticks']) for g in range(9, 18)),
            'pressure_ms_per_batch': ms(groups[20]['ticks']),
            'initial_free_bytes': groups[0]['free_before'],
            'final_free_bytes': groups[17]['free_after'],
            'mixed_min_largest_over_free_pct': min(100*r['largest']/r['free'] for r in rows['MIX']),
            'pressure': press,
        }
        assert run['initial_free_bytes'] - run['final_free_bytes'] == (294912 if arm == 'a34' else 0), name
        if arm != 'baseline':
            a35 = arm == 'a35'
            assert rows['META'] == [{'bytes': 6536}], name
            tables = rows['TABLE']
            assert [(r['wave'], r['cycles']) for r in tables] == [(0, 8), (1, 256), (2, 8)], name
            retained = [0, 0, 0] if a35 else [139264, 0, 131072]
            assert [r['retained'] for r in tables] == retained, name
            assert [r['before']-r['after'] for r in tables] == retained, name
            assert rows['NEIGHBOR'] == [{'level': level, 'retained': amount} for level, amount in
                                        enumerate([0, 0, 0] if a35 else [0, 8192, 16384])], name
            neighbor, = rows['NEIGHBOR_END']
            assert neighbor == ({'live_bytes': 16384, 'retained': 0} if a35 else
                                {'live_bytes': 28672, 'retained': 24576}), name
            charge, = rows['CHARGE']
            assert charge['mode'] == 1 and charge['charged'] == (16384 if a35 else 4096), name
            assert rows['FRAG'] == ([{'largest': 4608, 'old': 0, 'direct': 256}] if a35 else []), name
            assert rows['FAULT'] == ([{'point': f, 'status': 5, 'retained': 0} for f in (16, 8, 4)] if a35 else []), name
            workers = rows['WORK']
            assert [(w['id'], w['cpu'], w['done'], w['bad']) for w in workers] == [(0, 0, 128, 0), (1, 1, 128, 0)], name
            assert sum(w['busy'] for w in workers) > 0 and log.index('A35 WORK') < log.index('A35 PRESS'), name
            run.update(tables=tables, neighbor=neighbor, charge=charge, workers=workers,
                       faults=rows['FAULT'], fragmented_fit=rows['FRAG'])
            run['repeated_regions_ms'] = ms(tables[1]['ticks'])
        runs[name] = run
        arm_runs.append(run)

    summary[arm] = {k: bounds([r[k] for r in arm_runs]) for k in arm_runs[0]
                    if isinstance(arm_runs[0][k], (float, int))}

assert len(list(raw.glob('*-manifest.json'))) == len(runs)
print(json.dumps({'summary_min_median_max': summary, 'runs': runs}, indent=2))
