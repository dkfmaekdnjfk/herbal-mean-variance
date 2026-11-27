from pathlib import Path
import sys
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import apply_style, panel_label, finalize, C_BLUE, C_GREY

SRC = ROOT / 'results/final/261018_lianhua_pair'
OUT = ROOT / 'obsidian/99_Assets/figures/manuscript_261126'


def one(df, mask):
    rows = df.loc[mask]
    if len(rows) != 1:
        raise ValueError(f'Expected one row, got {len(rows)}')
    return rows.iloc[0]


def main():
    apply_style()
    plt.rcParams.update({'font.size': 9, 'axes.labelsize': 10,
                         'xtick.labelsize': 9, 'ytick.labelsize': 9,
                         'legend.fontsize': 9, 'axes.linewidth': 1.2,
                         'savefig.bbox': None})
    measured = pd.read_csv(SRC/'published_measurements.csv')
    split = pd.read_csv(SRC/'fixed_coefficients_covariance_split.csv')
    models = pd.read_csv(SRC/'sensitivity_models.csv')
    contrasts = pd.read_csv(SRC/'all_780_observed_batch_contrasts.csv')
    pair = one(split, split.component.eq('all_batch_differences'))
    model = one(models, models.response_rule.eq('published_PT') & models.include_S40.eq(True) & models.alpha.eq(1.0))
    close = contrasts.loc[contrasts.other5_standardized_RMS.le(.5)]
    chosen = close.loc[close.opposite_content_change & close.candidate_each_change_at_least_half_SD]
    other = close.drop(chosen.index)
    assert len(measured) == 40 and measured.sample_id.nunique() == 40
    assert len(contrasts) == 780 and len(close) == 26 and len(chosen) == 8
    assert abs(pair.pair_term - model.pair_term) < 1e-8
    assert abs((pair.pair_sum_variance - pair.pair_diagonal_variance) - pair.pair_term) < 1e-8
    fig, axes = plt.subplots(2, 2, figsize=(183/25.4, 165/25.4))
    a, b, c, d = axes.flat
    a.scatter(measured.forsythoside_A, measured.isochlorogenic_acid_B,
              s=28, color=C_BLUE, edgecolors='white', linewidths=.8)
    a.set_xlabel('Forsythoside A (mg/g)')
    a.set_ylabel('Isochlorogenic acid B (mg/g)')
    b.bar([0,1], [pair.pair_diagonal_variance/1000, pair.pair_sum_variance/1000],
          color=[C_GREY,'black'], width=.55)
    b.set_xticks([0,1], ['Covariance\nset to zero', 'Observed covariance\nincluded'])
    b.set_ylabel('Variance of summed\ncandidate contributions\n($10^3$ (U/µg)$^2$)')
    b.set_ylim(0, 19)
    for i, val in enumerate([pair.pair_diagonal_variance/1000,pair.pair_sum_variance/1000]):
        b.text(i, val+.45, f'{val:.2f}', ha='center', va='bottom', fontsize=9)
    c.bar([0,1], [pair.pair_term/1000, model.all_pair_sum/1000],
          color=[C_BLUE,C_GREY], width=.55)
    c.axhline(0,color='black',lw=1)
    c.set_xticks([0,1], ['Candidate pair', 'All 21\ncomponent pairs'])
    c.set_ylabel('Covariance contribution\n($10^3$ (U/µg)$^2$)')
    c.set_ylim(-5, 11)
    c.text(0,pair.pair_term/1000-.4,f'{pair.pair_term/1000:.2f}',ha='center',va='top',fontsize=9)
    c.text(1,model.all_pair_sum/1000+.35,f'{model.all_pair_sum/1000:.2f}',ha='center',va='bottom',fontsize=9)
    d.scatter(other.held_pair_prediction_change,other.observed_potency_change,
              s=22,color=C_GREY, marker='o',label='Other pairs (18)')
    d.scatter(chosen.held_pair_prediction_change,chosen.observed_potency_change,
              s=33,color=C_BLUE,marker='s',label='Opposing changes (8)')
    d.axhline(0, color=C_GREY, lw=.65, zorder=0)
    d.axvline(0, color=C_GREY, lw=.65, zorder=0)
    d.plot([-400,400],[-400,400],linestyle='--',color=C_GREY,lw=1)
    d.set(xlim=(-400,400),ylim=(-400,400),aspect='equal')
    d.set_xlabel('Predicted potency difference (U/µg)')
    d.set_ylabel('Observed potency difference (U/µg)')
    example = one(close, close.batch_i.eq('S17') & close.batch_j.eq('S24'))
    d.annotate('S17–S24', xy=(example.held_pair_prediction_change, example.observed_potency_change),
               xytext=(-350, 335), fontsize=9, arrowprops=dict(arrowstyle='-', lw=.8, color='black'))
    handles, labels = d.get_legend_handles_labels()
    d.legend(handles[::-1], labels[::-1], loc='upper center', bbox_to_anchor=(.5, 1.26),
             frameon=False, borderpad=0, labelspacing=.2, handletextpad=.4)
    for ax,letter in zip(axes.flat,'abcd'):
        panel_label(ax,letter,dx=-.11,dy=1.04)
    finalize(fig, 'Zhou et al. (2021): 40 batches; candidate pair: forsythoside A–isochlorogenic acid B.',
             'Ridge model: 7 components, penalty = 1. In d, other-component differences ≤ 0.5 SD (RMS).',
             height_in=.48)
    fig.texts[-1].set_fontsize(8)
    fig.texts[-1].set_color('black')
    fig.subplots_adjust(left=.16, right=.97, wspace=.45, hspace=.70)
    from validation import check_and_record
    check_and_record(fig, 'figure_5', dict(batches=40, all_pairs=780, nearby_pairs=26, opposing_pairs=8,
                                        pair_covariance=float(pair.pair_term), all_covariance=float(model.all_pair_sum)))
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ('svg', 'png'):
        fig.savefig(OUT/f'figure_5.{ext}', dpi=300, bbox_inches=None)
    plt.close(fig)


if __name__ == '__main__':
    main()
