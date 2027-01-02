"""Validate capture identity and counters, then summarize the bounded workloads."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median

here = Path(__file__).resolve().parent
raw = here / 'raw'


def load(name):
    return json.loads((raw / (name + '.json')).read_text())


def summarize(records):
    return [round(x, 3) for x in (min(records), median(records), max(records))]


fixtures = {False: load('fixture'), True: load('fixture-pressure')}
assert fixtures[False]['probe_source_sha256'] == sha256((here / 'probe.c').read_bytes()).hexdigest()
assert fixtures[False]['candidate_kernel_sha256'] == fixtures[True]['candidate_kernel_sha256']
assert fixtures[False]['native_base_sha256'] == fixtures[True]['native_base_sha256']
bootsets = defaultdict(list)
runs = {}
control = load('baseline-1-manifest')['modules']
for primary in ('baseline', 'padded', 'aligned', 'padded-pressure', 'aligned-pressure',
                'original-matched', 'candidate-matched'):
    overlap = primary.endswith('-pressure')
    matched = primary.endswith('-matched')
    arm = 'baseline' if matched else primary.removesuffix('-pressure')
    expected_mode = {'baseline': 2, 'padded': 0, 'aligned': 1}[arm]
    candidate = arm != 'baseline'
    fixture = fixtures[overlap]
    for count in range(1, 2 if overlap else 4):
        name = f'{primary}-{count}'
        manifest = load(name + '-manifest')
        lifecycle = load(name + '-lifecycle')
        expected_modules = dict(control)
        if candidate or primary == 'candidate-matched':
            expected_modules['kernel'] = fixture['candidate_kernel_sha256']
        assert manifest['modules'] == expected_modules and manifest['arm'] == primary, name
        assert manifest['base'] == fixture['baseline' if matched else primary] and lifecycle['base_unchanged'], name
        assert lifecycle['stop'] == 'marker' and lifecycle['seconds'] < 300, name
        log = (raw / (name + '-serial.log.txt')).read_text()
        records = defaultdict(list)
        for kind, values in re.findall(r'A34 (\w+) (.*)', log):
            records[kind].append({k: int(v) for k, v in re.findall(r'(\w+)=(-?\d+)', values)})
        assert records['DONE'] == [{'failures': 0}], name
        expected_checks = 15 if candidate else 3
        assert records['CHECK'] == [{}] * expected_checks, name
        assert len(re.findall(r'A34 CHECK .* PASS', log)) == expected_checks, name
        begin, = records['BEGIN']
        assert begin['mode'] == expected_mode and begin['cpus'] == 2 and begin['hz'] > 0, name
        groups = {r['group']: r for r in records['ORD']}
        assert len(records['ORD']) == len(groups) == 19 and set(groups) == {*range(18), 20}, name
        for r in groups.values():
            assert r['n'] == 256 and r['bad'] == 0, name
            assert r['free_before'] == r['free_after'] and r['largest_before'] == r['largest_after'], name
        mixed, = records['MIX_END']
        assert mixed['want'] == mixed['got'] == 440 and mixed['bad'] == 0, name
        assert mixed['free_before'] == mixed['free_after'] and mixed['largest_before'] == mixed['largest_after'], name
        assert [r['wave'] for r in records['MIX']] == list(range(20)), name
        press, = records['PRESS']
        assert press['held'] == 48 and press['native_before'] - press['native_pressure'] == 192 * 2**20, name
        assert press['native_before'] == press['native_after'] and press['largest_before'] == press['largest_after'], name

        def timing(g):
            return groups[g]['ticks'] * 1e6 / begin['hz']

        run = {
            'ordinary_pre_us_median_batch': round(median(timing(g) for g in range(9)), 3),
            'ordinary_post_us_median_batch': round(median(timing(g) for g in range(9, 18)), 3),
            'ordinary_pressure_us_batch': round(timing(20), 3),
            'mixed_min_largest_over_free_pct': round(min(r['largest'] / r['free'] for r in records['MIX'])*100, 6),
            'initial_free_bytes': groups[0]['free_before'],
            'pressure': press,
        }
        if candidate:
            charge, = records['CHARGE']
            assert charge['mode'] == expected_mode and charge['charged'] == (4096 if arm == 'aligned' else 8192), name
            tables = records['TABLE']
            assert [r['cycles'] for r in tables] == [8, 256, 8], name
            assert [r['retained'] for r in tables] == [139264, 0, 131072], name
            workers = records['WORK']
            assert [(w['id'], w['cpu'], w['done'], w['bad']) for w in workers] == [(0, 0, 128, 0), (1, 1, 128, 0)], name
            assert sum(w['busy'] for w in workers) > 0, name
            assert (log.index('A34 WORK') < log.index('A34 PRESS')) == overlap, name
            run.update(charge_bytes=charge['charged'], tables=tables, workers=workers)
        runs[name] = run
        bootsets[primary].append(run)

assert len(list(raw.glob('*-manifest.json'))) == len(runs)
metrics = ['ordinary_pre_us_median_batch', 'ordinary_post_us_median_batch',
           'ordinary_pressure_us_batch', 'mixed_min_largest_over_free_pct', 'initial_free_bytes']
summary = {
    arm: {metric: summarize([run[metric] for run in bootsets[arm]]) for metric in metrics}
    for arm in ('baseline', 'padded', 'aligned', 'original-matched', 'candidate-matched')
}
print(json.dumps({'summary_min_median_max': summary, 'runs': runs}, indent=2))
