"""Replay the extracted-table workflows, without requiring full-text paper files."""
from pathlib import Path
import importlib.util
import json
import sys
import numpy as np
import pandas as pd
from reproduce_models import ROOT, SCRIPTS, OUT, module, compare


def cnki():
    path = ROOT/'results/final/261127_seven_experiments_supp/all_comparisons.csv'
    m = module('261127_figure4_seven_experiments', 'make_supp_table_seven.py', 'cnki_tables')
    m.OUT = OUT/'cnki'
    m.main()
    for name in ('all_comparisons.csv', 'endpoint_direction_check.csv'):
        expected = path.parent/name
        assert (m.OUT/name).read_bytes() == expected.read_bytes(), name
        print('BYTE MATCH', name)
    df = pd.read_csv(path)
    ratio = (df.sd_AB/df.sd_A)**2
    np.testing.assert_allclose(ratio, df.variance_ratio_R, rtol=0, atol=5.1e-7)
    normal_x = (df.mean_AB-df.mean_A)/(df.mean_normal-df.mean_model)
    np.testing.assert_allclose(normal_x, df.x_shift_over_gap, rtol=0, atol=5.1e-7)
    plot_x = normal_x.copy()
    plot_x.loc[df.x_direction_source == 'author'] *= -1
    np.testing.assert_allclose(plot_x, df.x_improvement, rtol=0, atol=5.1e-7)
    off = df[(df.x_improvement != 0) & (df.variance_ratio_R != 1)]
    improved = off[off.x_improvement > 0]
    stats = dict(comparisons=len(df), experiments=df.panel.nunique(),
                 outcomes=len(df[['panel','table','endpoint']].drop_duplicates()),
                 on_reference_lines=len(df)-len(off), improved=len(improved),
                 lower=int((improved.variance_ratio_R < 1).sum()),
                 higher=int((improved.variance_ratio_R > 1).sum()),
                 half_or_less=int((improved.variance_ratio_R <= .5).sum()))
    assert stats == dict(comparisons=303, experiments=7, outcomes=91,
                        on_reference_lines=21, improved=224, lower=110, higher=114, half_or_less=45)
    (OUT/'cnki_counts.json').write_text(json.dumps(stats, indent=2)+'\n')
    print(stats)


def cxc():
    m = module('261025_cxc_mean_variance', 'analysis.py', 'cxc_analysis')
    data = pd.read_csv(ROOT/'results/final/261001c_herb_pair_analysis/transcribed/cxc_outcomes_all.csv')
    base = ROOT/'results/final/261025_cxc_mean_variance'
    meta = pd.read_csv(base/'endpoints.csv')
    assert len(data) == 143
    moments = m.moments_table(data, meta)
    env, pairs = m.all_envelopes(moments)
    frequencies, contrasts = m.uncertainty(data, moments, env, draws=50000, seed=261025)
    for name, frame in [('moments',moments),('selection_intervals',env),('pairwise_choices',pairs),
                        ('selection_uncertainty',frequencies),('contrasts',contrasts)]:
        compare(frame, base/f'{name}.csv')
        frame.to_csv(OUT/f'cxc_{name}.csv', index=False)
    print('CXC: 143 extracted rows; 99 formulation-outcome rows; 50,000 draws with original seed')


if __name__ == '__main__':
    {'cnki': cnki, 'cxc': cxc}[sys.argv[1]]()
