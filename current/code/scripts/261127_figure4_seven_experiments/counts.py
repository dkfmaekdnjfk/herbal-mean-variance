"""Counts for the text of sections 2.3.1 and 3.2.2 with six and with seven experiments (261127).

New file (table output only). Rows, x and the variance ratio come from run_main_overview.prepare, the function
behind the scatter panels, so the counts match the points that are drawn.
reach = (A+B mean - model mean) / (normal mean - model mean); the 0.8 cut of fig6_role_compare.py:15.
Output: tables/counts_by_experiment.csv and a printed check against the six-experiment numbers of the manuscript.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '261126_figure56_revision'))
import figure6  # noqa: E402
sys.path.insert(0, str(HERE))
import shenqi  # noqa: E402

rmo = figure6.rmo
shenqi.register(figure6, rmo)


def count(rows):
    out = dict(comparisons=len(rows), on_axes=0, toward=0, toward_lower=0, toward_higher=0, toward_half=0,
               half_reach_below=0, half_reach_at_or_above=0, away=0, away_lower=0)
    for r in rows:
        kind = figure6.quadrant(r)
        if kind == 'line':
            out['on_axes'] += 1
        elif r['x'] > 0:
            out['toward'] += 1
            out['toward_lower' if r['y'] < 1 else 'toward_higher'] += 1
            if r['y'] <= .5:
                out['toward_half'] += 1
                reach = (float(r['mAB']) - r['model_mean']) / (r['normal_mean'] - r['model_mean'])
                out['half_reach_below' if reach < .8 else 'half_reach_at_or_above'] += 1
        else:
            out['away'] += 1
            out['away_lower'] += r['y'] < 1
    return out


def main():
    cells, pairs = rmo.control_means()
    flags = shenqi.Flags({(f['set'], f['table'], f['endpoint'], f['group_A'], f['group_AB']): f
                          for f in rmo.read(rmo.FLAGS)})
    specs = {s['id']: s for s in figure6.SETS}
    specs[shenqi.SPEC['id']] = shenqi.SPEC
    table = []
    for sid in list(rmo.ORDER) + [shenqi.SPEC['id']]:
        rows, _, pair_set, _, _ = rmo.prepare(specs[sid], cells, pairs, flags)
        ns = sorted({int(float(r[k])) for r in rows for k in ('nA', 'nAB')})
        table.append(dict(set=sid, pairs=len(pair_set), outcomes=len(specs[sid]['endpoints']),
                          n_min=ns[0], n_max=ns[-1], **count(rows)))
    keys = [k for k in table[0] if k not in ('set', 'n_min', 'n_max')]
    six = {k: sum(t[k] for t in table[:6]) for k in keys}
    seven = {k: sum(t[k] for t in table) for k in keys}
    # Numbers printed in the 261126b manuscript for the six experiments (sections 2.3.1 and 3.2.2).
    assert (six['pairs'], six['outcomes'], six['comparisons'], six['on_axes']) == (25, 71, 263, 20), six
    assert (six['toward'], six['toward_lower'], six['toward_higher'], six['toward_half']) == (189, 97, 92, 43), six
    table += [dict(set='six experiments', n_min=min(t['n_min'] for t in table[:6]),
                   n_max=max(t['n_max'] for t in table[:6]), **six),
              dict(set='seven experiments', n_min=min(t['n_min'] for t in table[:7]),
                   n_max=max(t['n_max'] for t in table[:7]), **seven)]
    (HERE / 'tables').mkdir(exist_ok=True)
    with (HERE / 'tables' / 'counts_by_experiment.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    for t in table:
        print(t)
    for name, s in (('six', six), ('seven', seven)):
        print(name, f"lower {100 * s['toward_lower'] / s['toward']:.1f}%  higher {100 * s['toward_higher'] / s['toward']:.1f}%  "
                    f"half {100 * s['toward_half'] / s['toward']:.1f}%")
    print('dose gap', shenqi.DOSE_GAP)


if __name__ == '__main__':
    main()
