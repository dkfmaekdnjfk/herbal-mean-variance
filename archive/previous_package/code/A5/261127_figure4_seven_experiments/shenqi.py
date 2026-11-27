"""Shenqi pill split experiment (Li Shengzhi 2004 thesis) as a seventh set for the A vs A+B scatter panels (261127).

New file. The set definition follows the SETS entries of 261111_cnki_fig6/data.py (same keys); the loading, the
x and y definitions and the drawing are the existing functions (data.load_set, run_main_overview.prepare,
261126_figure56_revision/figure6.draw_experiment), called unchanged.

Source rows: results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv, key cnki:LiShengzhi2004_Shenqiwan_thesis
(2 pairs x 20 outcomes = 40 comparisons; normal and model groups in the same tables).
Groups and doses (ft/cnki_LiShengzhi2004_Shenqiwan_thesis.txt:1347-1354; pairs_tr_cnki.csv rows 20-21):
  Shenqi group 7.29 g/kg = Liuwei herbs 6.75 (75/81) + Guizhi-Fuzi 0.54 (6/81)
  Liuwei group 6.66 g/kg as printed, 1.3% below the Liuwei share of the Shenqi group
  Guizhi-Fuzi group 0.54 g/kg
Model: retinoic acid, male Wistar rats, 10 per group at allocation (ft:1338-1345); n in the tables is 9 or 10.

data.load_set asserts that the printed A dose equals the A share of the mixture to 1e-9. For this set the printed
Liuwei dose differs by 1.3%, so the check is done here with an explicit relative tolerance and the gap is recorded;
load_set is then called with the A label set to the mixture share. Drawing and row records use the printed dose.
The rounding/extreme-CV audit of 261111_cnki_fig6/audit_points.py was run for these 40 points on 261127
(audit_shenqi_points.py): no point is flagged.
"""
import csv

KEY = 'cnki:LiShengzhi2004_Shenqiwan_thesis'
MIX = {'LW': 6.75, 'GF': 0.54}
SPEC = dict(
    id='shenqi_lishengzhi2004', key=KEY, label='Shenqi pill split formulas, rat osteoporosis (Li Shengzhi 2004)',
    tables=None, herbs=['LW', 'GF'], unit_dose='crude-herb g/kg/day',
    A={'六味组': ('LW 6.66', 0, 'full'), '桂附组': ('GF 0.54', 1, 'full')},
    A_dose_rel_tol=0.015,
    mix=lambda g: MIX, n='n = 9–10 rats/group',
    abbr='LW: six herbs of Liuwei Dihuang; GF: Cinnamomi Ramulus + Aconiti Lateralis Radix Praeparata. Shenqi 7.29 = LW 6.75 + GF 0.54.',
    source='Li Shengzhi 2004 thesis, Tables 1–7.',
    endpoints={('表1', '左股骨 BMD'): ('Left femur bone mineral density', 'g/cm²'),
               ('表2', 'CT'): ('Serum calcitonin', 'pg/mL'), ('表2', 'T'): ('Serum testosterone', 'ng/dL'),
               ('表3', 's-Ca'): ('Serum calcium', 'mmol/L'), ('表3', 's-P'): ('Serum phosphorus', 'mmol/L'),
               ('表3', 's-ALP'): ('Serum alkaline phosphatase', 'U/L'), ('表3', 's-ACP'): ('Serum acid phosphatase', 'U/L'),
               ('表4', 'Ca'): ('Bone calcium', 'mg/g'), ('表4', 'P'): ('Bone phosphorus', 'mg/g'),
               ('表5', '最大载量'): ('Maximum load', 'unit not printed'), ('表5', '弹性模量'): ('Elastic modulus', 'unit not printed'),
               ('表5', '最大挠度'): ('Maximum deflection', 'unit not printed'),
               ('表6', 'TBV'): ('Trabecular bone volume', '%'), ('表6', 'TRS'): ('Trabecular resorption surface', '%'),
               ('表6', 'TFS'): ('Trabecular formation surface', '%'), ('表6', 'AFS'): ('Active formation surface', '%'),
               ('表6', 'MAR'): ('Mineral apposition rate', 'μm/d'), ('表6', 'BFR'): ('Bone formation rate', 'μm/d'),
               ('表7', 'TGF-β1'): ('TGF-β1 positive cells', 'cells/HP'), ('表7', 'bFGF'): ('bFGF positive cells', 'cells/HP')})
DOSE_GAP = {}      # group -> (printed dose, share in the mixture, relative gap); filled when the set is loaded

# ---- direction of improvement (261127 user decision after the direction check, shenqi_direction_check.py)
# The x axis counts a shift as an improvement when it goes from the model mean toward the normal mean. That rule
# captures effects that reverse what the model changed. Serum alkaline phosphatase is the one outcome of the 91 for
# which the author states the opposite direction: the model does not lower it (normal 104.1 +/- 30.2, model
# 130.5 +/- 34.2, n 10 each), the author describes the retinoic acid model as activating osteoclasts without
# inhibiting osteoblasts (ft:2205-2207) and reads the rise under treatment as stimulation of osteoblasts
# (ft:1905-1906, 2396-2398). For this outcome the improvement direction is the author's (increase), so x changes sign.
AUTHOR_DIRECTION = {('表3', 's-ALP'): 1}


def author_direction(original):
    def prepare(spec, cells, pairs, flags):
        out = original(spec, cells, pairs, flags)
        if spec['id'] != SPEC['id']:
            return out
        for r in out[0]:
            sign = AUTHOR_DIRECTION.get((r['table'], r['endpoint']), r['favorable_sign'])
            r['direction_source'] = 'normal-model' if sign == r['favorable_sign'] else 'author'
            if r['direction_source'] == 'author':
                r['x_normal_direction'] = r['x']
                r['x'], r['favorable_sign'] = -r['x'], sign
                r['grey'] = int(r['x'] > 0 and r['y'] < 1)
            assert (r['x'] > 0) == (r['mean_difference'] * r['favorable_sign'] > 0)
        assert sum(r['direction_source'] == 'author' for r in out[0]) == 2 * len(AUTHOR_DIRECTION)
        return out
    return prepare


def tolerant(original):
    def load(spec):
        tol = spec.get('A_dose_rel_tol')
        if tol is None:
            return original(spec)
        mix, matched = spec['mix'](None), {}
        for group, (label, slot, fill) in spec['A'].items():
            herb, printed = label.split()[0], float(label.split()[1])
            gap = abs(printed - mix[herb]) / mix[herb]
            assert gap <= tol, (group, printed, mix[herb])
            DOSE_GAP[group] = (printed, mix[herb], gap)
            matched[group] = (f'{herb} {mix[herb]:g}', slot, fill)
        return original(dict(spec, A=matched))
    return load


def register(figure6, rmo):
    """Names and titles for draw_experiment; rmo.prepare then loads this set through the tolerant dose check."""
    figure6.NAME.update(LW='Liuwei herbs', GF='Guizhi–Fuzi')
    figure6.TITLE[SPEC['id']] = 'Shenqi pill split, rat osteoporosis'
    figure6.SOURCE[SPEC['id']] = 'Li Shengzhi 2004 thesis, Tables 1–7'
    rmo.load_set = tolerant(rmo.load_set)
    rmo.prepare = author_direction(rmo.prepare)


class Flags(dict):
    """Existing point flags; the new set has none (audit_shenqi_points.py: 0 of 40 flagged), so its rows get unset flags."""
    def __missing__(self, key):
        if key[0] == SPEC['id']:
            return dict(round_flag=0, extreme_flag=0, gray_touch_boundary=0)
        raise KeyError(key)


def write_rows(rows, folder):
    folder.mkdir(exist_ok=True)
    with (folder / 'shenqi_rows.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


# ---- display of comparisons whose x cannot be drawn on the panel scale
# Serum calcium (Table 3): normal 2.83, model 2.84 mmol/L. The model-normal gap is 0.01, so
# x = (A+B mean - A mean) / (normal - model) is -16 and -12 for the two comparisons. They stay in the rows,
# the records and the quadrant counts; on the panel they are drawn at the left edge as left-pointing triangles
# with their x values printed. Rule used here: |x| > OFF_SCALE. No other comparison of the seven sets exceeds it
# (largest |x| elsewhere: 1.97).
OFF_SCALE = 5


def display_rows(rows, rmo):
    """Copies for drawing: off-scale rows are moved to the left edge of the limits of the remaining rows."""
    kept = [r for r in rows if abs(r['x']) <= OFF_SCALE]
    off = [r for r in rows if abs(r['x']) > OFF_SCALE]
    assert all(r['x'] < 0 for r in off)
    (x0, x1), _ = rmo.panel_lims(kept)
    edge = x0 - .09 * (x1 - x0)
    shown = [dict(r, x=edge, true_x=r['x']) if abs(r['x']) > OFF_SCALE else r for r in rows]
    return shown, [r for r in shown if 'true_x' in r]


def mark_off_scale(ax, off, size, offset=(4, -9), va='top'):
    """offset, va: where the x values are printed relative to the lower triangle (defaults: four-row draft)."""
    if not off:
        return
    edge = off[0]['x']
    for line in ax.lines:
        if len(line.get_xdata()) == 1 and line.get_xdata()[0] == edge and line.get_marker() == 'o':
            line.set_marker('<')
    values = ', '.join(f"{r['true_x']:.0f}".replace('-', '−') for r in sorted(off, key=lambda r: r['true_x']))
    low = min(r['y'] for r in off)
    ax.annotate(f'serum Ca\nx = {values}', (edge, low), xytext=offset, textcoords='offset points',
                fontsize=size, ha='left', va=va, linespacing=1.1)
