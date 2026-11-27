"""Supplementary table for Figure 4d-j with seven experiments: one row per plotted comparison, 303 rows (261127).

Copied from 261111_cnki_fig6/make_supp_table.py (cp, then edited). The row logic of the six existing experiments is
unchanged: points come from run_main_overview.prepare and are asserted against the 261111 v15 plot table, and the
263 existing rows are asserted equal, column by column, to results/final/261112_fig6_cnki_supp/fig6_all_comparisons.csv.
Changes:
- the Shenqi pill split experiment (Li Shengzhi 2004 thesis, 40 comparisons) is added through shenqi.py; its points
  are asserted against tables/shenqi_rows.csv and its audit flags come from tables/shenqi_point_flags.csv;
- panel letters and comparison ids follow Figure 4 of the manuscript (d-j, order of figure4_rows_2_2_3.py);
  the id of the 261112 table (panels b-g of the former Figure 6) is kept in comparison_id_261112;
- x_improvement is the plotted x (positive = direction of improvement) and x_direction_source says whether that
  direction is normal-model or the author's (serum alkaline phosphatase of the Shenqi experiment, shenqi.AUTHOR_DIRECTION);
  x_shift_over_gap stays the ratio to the normal-model gap for every row;
- the endpoint direction table is the 71 existing endpoints plus the 20 Shenqi endpoints
  (tables/shenqi_direction_check.csv), written with common columns.

Run: python3 code/scripts/261127_figure4_seven_experiments/make_supp_table_seven.py
Output: results/final/261127_seven_experiments_supp/all_comparisons.csv, endpoint_direction_check.csv, metadata.json
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '261126_figure56_revision'))
import figure6  # noqa: E402  (puts 261111_cnki_fig6 on the path: data, run_main_overview, run_main_v15)
sys.path.insert(0, str(HERE))
import shenqi  # noqa: E402

rmo = figure6.rmo
from data import ROOT, SETS  # noqa: E402
from run_main_v15 import NAME  # noqa: E402  herb names as in the figure legend

shenqi.register(figure6, rmo)
NAME = dict(NAME, LW='Liuwei herbs', GF='Guizhi–Fuzi')
SHENQI = shenqi.SPEC['id']
OLD_TABLE = ROOT / 'results/final/261112_fig6_cnki_supp/fig6_all_comparisons.csv'
OUT = ROOT / 'results/final/261127_seven_experiments_supp'
SHENQI_ROWS = HERE / 'tables/shenqi_rows.csv'
SHENQI_FLAGS = HERE / 'tables/shenqi_point_flags.csv'
SHENQI_DIRECTION = HERE / 'tables/shenqi_direction_check.csv'
PLOT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v15/fig6_main_v15_plot_data.csv'
FT = 'results/runs/2611/261111_cnki_cui_like/ft/'
PANEL_261112 = dict(zip(rmo.ORDER, 'bcdefg'))        # panels of the former Figure 6 (ids of the 261112 table)
# Figure 4 panels of the manuscript, order of figure4_rows_2_2_3.DRAW
DRAW = ['zhizibaipi_lilei2014', 'taoren_dahuang_yan2017', 'huangqi_gegen_liu2014_2017', SHENQI,
        'jinquegen_shenxiao_nie2022', 'danggui_honghua_jin2017_rat', 'danggui_honghua_jin2017_mouse']
PANEL = dict(zip(DRAW, 'defghij'))
assert sorted(DRAW) == sorted(list(rmo.ORDER) + [SHENQI])
TEXT = {
    'cnki:Yan2017_TaorenDahuang_RSM': 'cnki_Yan2017_TaorenDahuang_RSM.txt',
    'cnki:LiLei2014_Zhizibaipi_thesis': 'cnki_LiLei2014_Zhizibaipi_thesis.txt',
    'cnki:LiuYe2014_HuangqiGegen_thesis': 'cnki_LiuYe2014_HuangqiGegen_thesis.txt',
    'cnki:Nie2022_JinquegenShenxiao_thesis': 'cnki_Nie2022_JinquegenShenxiao_thesis.txt',
    'cnki:Jin2017_DangguiHonghua_thesis': 'cnki_Jin2017_DangguiHonghua_thesis.txt',
    shenqi.KEY: 'cnki_LiShengzhi2004_Shenqiwan_thesis.txt',
}
LQ_TEXT = 'cnki_LiuQian2017_HuangqiGegen_thesis.txt'   # 표 이름이 刘倩表N 인 칸은 刘倩 학위논문의 줄

NOT_POSSIBLE = 'not possible: only significance marks printed'
NIE, LIU = 'jinquegen_shenxiao_nie2022', 'huangqi_gegen_liu2014_2017'
# (set, table, endpoint) -> (원문 P 를 재현하는 n, 비고). '재현' = 인쇄 자리 반올림 폭 안의 mean·SD 4,000회 중
# 원문 P 와 소수 셋째 자리까지 같은 경우가 있음. 근거: 아래 두 CSV 의 share_reproducing_printed > 0 인 n_tried.
N_BACKCALC = {
    (NIE, '表5', 'BUN'): ('7', ''), (NIE, '表5', 'Scr'): ('7', ''),
    (NIE, '表7', 'CD68'): ('8-12', 'printed n 10 exceeds surviving rats (sham 9, model 9, treated 7); counting unit not stated'),
    (NIE, '表7', 'iNOS'): ('7-12', 'printed n 10 exceeds surviving rats (sham 9, model 9, treated 7); counting unit not stated'),
    (NIE, '表9', 'p-p38MAPK/p38MAPK'): ('4', ''), (NIE, '表9', 'OPN/β-actin'): ('4', ''),
    (NIE, '表9', 'TGF-β1/β-actin'): ('4', ''),
    (NIE, '表11', 'OPN mRNA 相对表达量'): ('7-8', 'printed n 8 exceeds treated-group survivors (7); one right kidney per rat'),
    (NIE, '表11', 'TGF-β1 mRNA 相对表达量'): ('7', 'printed n 8 exceeds treated-group survivors (7); one right kidney per rat'),
    (LIU, '表1', '治疗30d血糖'): ('11', ''),
    (LIU, '表2', 'CHO'): ('none (closest 8)', 'printed n 11; no exclusion reported'),
    (LIU, '表2', 'TG'): ('8', 'printed n 11; no exclusion reported'),
    (LIU, '表4', 'ADPN'): ('11', ''), (LIU, '表4', 'GLUT4'): ('11', ''), (LIU, '表4', 'INS'): ('11', ''),
    (LIU, '表4', 'LEP'): ('6-15', ''),
    (LIU, '表6', 'IL-12'): ('none', ''), (LIU, '表6', 'IL-15'): ('11-12', ''),
    (LIU, '刘倩表6', 'InsR'): ('6-15', ''), (LIU, '刘倩表6', 'TNF-α'): ('3-15', ''),
    (LIU, '刘倩表7', 'AdipoR1'): ('3', 'printed n 11; Liu Ye liver mRNA Table 8 is n 3'),
    (LIU, '刘倩表7', 'AMPK'): ('none (closest 5)', 'printed n 11; other four Liu Qian mRNA outcomes reproduce at n 3'),
    (LIU, '刘倩表7', 'GLUT-4'): ('3', 'printed n 11; Liu Ye liver mRNA Table 8 is n 3'),
    (LIU, '刘倩表8', 'p38 MAPK'): ('3', 'printed n 11; Liu Ye liver mRNA Table 8 is n 3'),
    (LIU, '刘倩表8', 'PPARα'): ('3', 'printed n 11; Liu Ye liver mRNA Table 8 is n 3'),
}
NO_P = 'not computed: no factorial P printed for this table'
DIRECTION = ROOT / 'results/final/261112_fig6_cnki_supp/endpoint_direction_check.csv'
YAN_NOTE = 'model change and drug improvement (改善) stated separately; no raise/lower verb for the drug effect'
# 원저자 방향의 근거가 간접적이거나 원문 서술이 어긋나는 지표 (Supplementary_Figure6_CNKI.md 의 대조 절과 같은 내용)
DIRECTION_NOTE = {
    ('表6-4', 'Liver lesion score'): 'author states attenuation of injury; score is a weighted injury grade (lines 3238, 3569)',
    ('表4', 'adiponectin'): 'no drug effect reported; author states model below normal and no raising effect (lines 114, 1132)',
    ('表4', 'leptin'): 'Results/Discussion: raised and improved (lines 124, 1126-1134); conclusion says lowered '
                      '(lines 156, 1207, 1226), inconsistent with Table 4 where all drug groups exceed model',
    ('表4', 'GLUT4'): 'Results: raised (lines 121, 1125-1126); one Discussion sentence says down-regulated (lines 1129-1130)',
    ('表2-1-1', 'Reduced viscosity, high shear'): 'not stated; text WBRV (lines 2214-2239) matches only the low-shear '
                      'significance marks in the Table 2-1-1 page image (p-050)',
}
N_UNIT_UNSTATED = {(NIE, '表7'), (NIE, '表11')}
# Shenqi experiment: the thesis prints the SAS factorial output for Table 1 only (check_shenqi_n_from_anova.py,
# tables/shenqi_n_from_anova.csv). Every table prints the number of rats per group (例数).
SHENQI_N = {('表1', '左股骨 BMD'): (
    '9-10 as printed',
    'SAS output for Table 1 (N 38, error DF 34, grand mean, error SS, model SS) is reproduced by the printed n; '
    'the three factor SS are not reproduced from the Table 1 means')}
DIRECTION_COLUMNS = ['panel', 'panel_261112', 'source_text', 'table', 'endpoint', 'endpoint_printed', 'mean_normal',
                     'mean_model', 'gap_direction', 'author_direction', 'agree_final', 'x_direction_used',
                     'x_direction_source', 'basis', 'quote_zh', 'quote_ko_literal', 'line',
                     'author_direction_agent', 'agree_agent', 'note_agent', 'verified_note']


def read(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def cell_index():
    """전사 칸 + 쪽 이미지 대조 보정 5칸(ocr_check_261111.csv, 쌍점·소수점 누락). effects.csv 와 같은 값이 되게 한다."""
    out = {}
    for path in rmo.TR.glob('cells_tr_cnki_*.csv'):
        for c in read(path):
            c['image_corrected'] = ''
            out[(c['key'], c['table'], c['group'], c['endpoint'])] = c
    for o in read(rmo.TR / 'ocr_check_261111.csv'):
        c = out[(o['key'], o['table'], o['group'], o['endpoint'])]
        assert o['verdict'] == '불일치' and c[o['field']] == o['text_value'], o
        c[o['field']] = o['image_value']
        c['image_corrected'] = f"{o['field']} {o['text_value']} -> {o['image_value']} (page image)"
    return out


def fnum(s):
    return float(s)


def direction_table():
    """71 endpoints of the 261112 table + 20 Shenqi endpoints, common columns, Figure 4 panel order."""
    letter = {PANEL_261112[sid]: PANEL[sid] for sid in rmo.ORDER}
    rows = []
    for d in read(DIRECTION):
        assert d['agree_final'] in ('yes', 'not_stated'), d
        rows.append(dict(d, panel=letter[d['panel']], panel_261112=d['panel'],
                         author_direction=d['gap_direction'] if d['agree_final'] == 'yes' else 'none',
                         x_direction_used=d['gap_direction'], x_direction_source='normal-model'))
    assert len(rows) == 71
    new = read(SHENQI_DIRECTION)
    assert len(new) == 20 and all(d['panel'] == PANEL[SHENQI] for d in new)
    rows += [dict(d, panel_261112='', author_direction_agent='', agree_agent='', note_agent='') for d in new]
    assert all(set(r) == set(DIRECTION_COLUMNS) for r in rows)
    rows.sort(key=lambda r: r['panel'])           # stable: keeps the order inside each panel
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cells_mean, pairs = rmo.control_means()
    cells = cell_index()
    direction_rows = direction_table()
    direc = {(d['source_text'], d['table'], d['endpoint']): d for d in direction_rows}
    assert len(direc) == 91
    d_used = set()
    flags = {(f['set'], f['table'], f['endpoint'], f['group_A'], f['group_AB']): f
             for f in read(rmo.FLAGS) + read(SHENQI_FLAGS)}
    plot = {(p['set'], p['table'], p['endpoint'], p['group_A'], p['group_AB']): p
            for p in read(PLOT) + read(SHENQI_ROWS)}
    specs = {s['id']: s for s in SETS}
    specs[SHENQI] = shenqi.SPEC
    rows_out, n_used = [], set()
    for sid in DRAW:
        spec = specs[sid]
        rows, order, pair_set, mixtures, colors = rmo.prepare(spec, cells_mean, pairs, flags)
        rows.sort(key=lambda r: (order.index((r['table'], r['endpoint'])), r['group_A'], r['group_AB']))
        for i, r in enumerate(rows, 1):
            k5 = (sid, r['table'], r['endpoint'], r['group_A'], r['group_AB'])
            p, f = plot[k5], flags[k5]
            # 그림 자료와 같은 점인지 단언(다시 계산하지 않음)
            assert abs(float(p['x_mean_shift_over_gap']) - r['x']) < 1e-12 and abs(float(p['variance_ratio']) - r['y']) < 1e-12
            source = r.get('direction_source', 'normal-model')     # set by shenqi.author_direction for the Shenqi rows
            assert (sid == SHENQI) == ('direction_source' in r) and p.get('x_direction_source', source) == source, k5
            pr = pairs[r['pair_id']]
            base = (r['key'], r['table'])
            cA, cAB = cells[base + (r['group_A'], r['endpoint'])], cells[base + (r['group_AB'], r['endpoint'])]
            cN, cM = cells[base + (pr['group_normal'], r['endpoint'])], cells[base + (pr['group_model'], r['endpoint'])]
            for c, m, s in ((cA, r['mA'], r['sdA']), (cAB, r['mAB'], r['sdAB'])):
                assert fnum(c['mean']) == fnum(m) and fnum(c['disp']) == fnum(s), (k5, c)
            text = LQ_TEXT if r['table'].startswith('刘倩') else TEXT[r['key']]
            name, unit = spec['endpoints'][(r['table'], r['endpoint'])]
            kk = (sid, r['table'], r['endpoint'])
            if sid in (NIE, LIU):
                nb, note = N_BACKCALC.get(kk, (NO_P, ''))
                if kk in N_BACKCALC:
                    n_used.add(kk)
            elif sid == SHENQI:
                nb, note = SHENQI_N.get((r['table'], r['endpoint']), (NO_P, ''))
                if (r['table'], r['endpoint']) in SHENQI_N:
                    n_used.add(kk)
            else:
                nb, note = NOT_POSSIBLE, ''
            endpoint = name.replace('$^{-1}$', '⁻¹').replace('$^{9}$', '⁹').replace('$^{12}$', '¹²')
            dk = (FT + text, r['table'], endpoint)
            d = direc[dk]
            d_used.add(dk)
            gap_dir = 'up' if fnum(cN['mean']) > fnum(cM['mean']) else 'down'
            assert d['gap_direction'] == gap_dir, dk
            if d['agree_final'] == 'yes':
                a_dir = gap_dir
            elif d['agree_final'] == 'no':            # author states the direction opposite to normal-model
                a_dir = {'up': 'down', 'down': 'up'}[gap_dir]
                assert d['author_direction'] == a_dir and source == 'author', dk
            else:
                assert d['agree_final'] == 'not_stated', dk
                a_dir = 'not stated'
            assert d['x_direction_source'] == source and (source == 'author') == (d['agree_final'] == 'no'), dk
            old_id = f"{PANEL_261112[sid]}{i:02d}" if sid != SHENQI else ''
            d_note = DIRECTION_NOTE.get((r['table'], endpoint), YAN_NOTE if sid == rmo.ORDER[0] else '')
            rows_out.append(dict(
                comparison_id=f"{PANEL[sid]}{i:02d}", panel=PANEL[sid], comparison_id_261112=old_id,
                experiment=spec['label'],
                source_text=FT + text, table=r['table'], endpoint_printed=r['endpoint'],
                endpoint=endpoint,
                unit=unit.replace('$^{9}$', '⁹').replace('$^{12}$', '¹²'),
                group_A=r['group_A'], A_dose=spec['A'][r['group_A']][0], group_AB=r['group_AB'], AB_dose=r['AB_label'],
                dose_unit=spec['unit_dose'], B_added=NAME[r['B_added']],
                shared_AB_id=r['shared_id'],
                image_corrected='; '.join(x for x in (cA['image_corrected'], cAB['image_corrected'], cN['image_corrected'], cM['image_corrected']) if x),
                mean_A=cA['mean'], sd_A=cA['disp'], n_A=cA['n'], line_A=cA['src_line'],
                mean_AB=cAB['mean'], sd_AB=cAB['disp'], n_AB=cAB['n'], line_AB=cAB['src_line'],
                mean_normal=cN['mean'], sd_normal=cN['disp'], n_normal=cN['n'], line_normal=cN['src_line'],
                mean_model=cM['mean'], sd_model=cM['disp'], n_model=cM['n'], line_model=cM['src_line'],
                gap_normal_minus_model=round(fnum(cN['mean']) - fnum(cM['mean']), 10),
                mean_diff_AB_minus_A=round(r['mean_difference'], 10),
                x_shift_over_gap=round(r.get('x_normal_direction', r['x']), 6),
                x_improvement=round(r['x'], 6), x_direction_source=source,
                variance_ratio_R=round(r['y'], 6), grey_region=r['grey'],
                R_low_rounding=f['vr_lo'], R_high_rounding=f['vr_hi'], flag_rounding_span_gt4=f['round_flag'],
                flag_grey_touches_R1=f['gray_touch_boundary'], flag_mean_sign_within_rounding=f['mean_sign_by_rounding'],
                flag_extreme_cv=f['extreme_flag'], extreme_cv_groups=f['extreme_groups'],
                n_unit_stated=0 if (sid, r['table']) in N_UNIT_UNSTATED else 1,
                n_reproducing_printed_P=nb, n_note=note,
                author_direction=a_dir, direction_note=d_note))
    assert len(rows_out) == 303, len(rows_out)
    assert sum(r['x_direction_source'] == 'author' for r in rows_out) == 2 * len(shenqi.AUTHOR_DIRECTION)
    assert all((r['x_improvement'] == r['x_shift_over_gap']) == (r['x_direction_source'] == 'normal-model') for r in rows_out)
    expected = set(N_BACKCALC) | {(SHENQI,) + k for k in SHENQI_N}
    assert n_used == expected, expected ^ n_used
    assert d_used == set(direc), set(direc) - d_used
    path = OUT / 'all_comparisons.csv'
    with path.open('w', encoding='utf-8', newline='') as handle:
        w = csv.DictWriter(handle, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    # the 263 rows of the six existing experiments: every column of the 261112 table has the same text
    old = {o['comparison_id']: o for o in read(OLD_TABLE)}
    written = [w for w in read(path) if w['comparison_id_261112']]
    assert len(old) == 263 and {w['comparison_id_261112'] for w in written} == set(old)
    for w in written:
        o = old[w['comparison_id_261112']]
        assert w['x_improvement'] == w['x_shift_over_gap'] and w['x_direction_source'] == 'normal-model'
        for column in o:
            if column not in ('comparison_id', 'panel'):
                assert w[column] == o[column], (w['comparison_id'], column, w[column], o[column])
    dpath = OUT / 'endpoint_direction_check.csv'
    with dpath.open('w', encoding='utf-8', newline='') as handle:
        w = csv.DictWriter(handle, fieldnames=DIRECTION_COLUMNS)
        w.writeheader()
        w.writerows(direction_rows)
    tally = {k: sum(d['agree_final'] == k for d in direction_rows) for k in ('yes', 'no', 'not_stated')}
    assert tally == dict(yes=87, no=1, not_stated=3), tally
    per_panel = {PANEL[sid]: sum(r['panel'] == PANEL[sid] for r in rows_out) for sid in DRAW}
    meta = dict(script='code/scripts/261127_figure4_seven_experiments/make_supp_table_seven.py', rows=len(rows_out),
                rows_per_figure4_panel=per_panel, endpoints=len(direction_rows), author_direction_agreement=tally,
                rows_equal_to_261112_table=len(written),
                inputs={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (PLOT, rmo.FLAGS, ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv',
                                  ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/liu2014_2017/n_from_anova_p.csv',
                                  ROOT / 'results/runs/2611/261111_cnki_fig6/nie_n_explained/n_from_anova_p.csv',
                                  DIRECTION, OLD_TABLE, SHENQI_ROWS, SHENQI_FLAGS, SHENQI_DIRECTION,
                                  HERE / 'tables/shenqi_n_from_anova.csv')},
                output_sha256={path.name: hashlib.sha256(path.read_bytes()).hexdigest(),
                               dpath.name: hashlib.sha256(dpath.read_bytes()).hexdigest()})
    (OUT / 'metadata.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    print(path, len(rows_out), per_panel)
    print(dpath, len(direction_rows), tally)


if __name__ == '__main__':
    main()
