"""Figure 6(CNKI 15판) 보충표: 그림의 점 263개 전부를 한 행씩 (261112j).

이 파일은 새로 썼다. 점의 계산(x, R, 공유 군, B)은 run_main_overview.prepare 를 그대로 불러 쓰고 다시 계산하지 않는다.
더하는 것: 정상·model group 의 mean·SD·n·원문 줄, A·A+B 의 원문 줄, 점검 표식(point_audit/point_flags.csv),
n 역산 결과(n_check/liu2014_2017/n_from_anova_p.csv, nie_n_explained/n_from_anova_p.csv 를 사람이 옮긴 표 N_BACKCALC).
검토 [[Review 261111 Figure 6 본문 배치와 가로축]] §4.4 의 1–5 항목을 열로 둔다. 5 항목(원저자 방향)은
endpoint_direction_check.csv(merge_direction_check.py, 지표 71개 원문 대조)를 지표 단위로 결합한다.

실행: /tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/make_supp_table.py
출력: results/final/261112_fig6_cnki_supp/fig6_all_comparisons.csv, metadata.json
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_main_overview as rmo  # noqa: E402
from data import ROOT, SETS  # noqa: E402
from run_main_v15 import NAME  # noqa: E402  본초 영문 이름(그림 범례와 같게)

OUT = ROOT / 'results/final/261112_fig6_cnki_supp'
PLOT = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v15/fig6_main_v15_plot_data.csv'
FT = 'results/runs/2611/261111_cnki_cui_like/ft/'
PANEL = dict(zip(rmo.ORDER, 'bcdefg'))
TEXT = {
    'cnki:Yan2017_TaorenDahuang_RSM': 'cnki_Yan2017_TaorenDahuang_RSM.txt',
    'cnki:LiLei2014_Zhizibaipi_thesis': 'cnki_LiLei2014_Zhizibaipi_thesis.txt',
    'cnki:LiuYe2014_HuangqiGegen_thesis': 'cnki_LiuYe2014_HuangqiGegen_thesis.txt',
    'cnki:Nie2022_JinquegenShenxiao_thesis': 'cnki_Nie2022_JinquegenShenxiao_thesis.txt',
    'cnki:Jin2017_DangguiHonghua_thesis': 'cnki_Jin2017_DangguiHonghua_thesis.txt',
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cells_mean, pairs = rmo.control_means()
    cells = cell_index()
    direc = {(d['source_text'], d['table'], d['endpoint']): d for d in read(DIRECTION)}
    assert len(direc) == 71
    d_used = set()
    flags = {(f['set'], f['table'], f['endpoint'], f['group_A'], f['group_AB']): f for f in read(rmo.FLAGS)}
    plot = {(p['set'], p['table'], p['endpoint'], p['group_A'], p['group_AB']): p for p in read(PLOT)}
    specs = {s['id']: s for s in SETS}
    rows_out, n_used = [], set()
    for sid in rmo.ORDER:
        spec = specs[sid]
        rows, order, pair_set, mixtures, colors = rmo.prepare(spec, cells_mean, pairs, flags)
        rows.sort(key=lambda r: (order.index((r['table'], r['endpoint'])), r['group_A'], r['group_AB']))
        for i, r in enumerate(rows, 1):
            k5 = (sid, r['table'], r['endpoint'], r['group_A'], r['group_AB'])
            p, f = plot[k5], flags[k5]
            # 그림 자료와 같은 점인지 단언(다시 계산하지 않음)
            assert abs(float(p['x_mean_shift_over_gap']) - r['x']) < 1e-12 and abs(float(p['variance_ratio']) - r['y']) < 1e-12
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
            else:
                assert d['agree_final'] == 'not_stated', dk
                a_dir = 'not stated'
            d_note = DIRECTION_NOTE.get((r['table'], endpoint), YAN_NOTE if sid == rmo.ORDER[0] else '')
            rows_out.append(dict(
                comparison_id=f"{PANEL[sid]}{i:02d}", panel=PANEL[sid], experiment=spec['label'],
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
                mean_diff_AB_minus_A=round(r['mean_difference'], 10), x_shift_over_gap=round(r['x'], 6),
                variance_ratio_R=round(r['y'], 6), grey_region=r['grey'],
                R_low_rounding=f['vr_lo'], R_high_rounding=f['vr_hi'], flag_rounding_span_gt4=f['round_flag'],
                flag_grey_touches_R1=f['gray_touch_boundary'], flag_mean_sign_within_rounding=f['mean_sign_by_rounding'],
                flag_extreme_cv=f['extreme_flag'], extreme_cv_groups=f['extreme_groups'],
                n_unit_stated=0 if (sid, r['table']) in N_UNIT_UNSTATED else 1,
                n_reproducing_printed_P=nb, n_note=note,
                author_direction=a_dir, direction_note=d_note))
    assert len(rows_out) == 263, len(rows_out)
    assert n_used == set(N_BACKCALC), set(N_BACKCALC) - n_used
    assert d_used == set(direc), set(direc) - d_used
    path = OUT / 'fig6_all_comparisons.csv'
    with path.open('w', encoding='utf-8', newline='') as handle:
        w = csv.DictWriter(handle, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    meta = dict(script='code/scripts/261111_cnki_fig6/make_supp_table.py', rows=len(rows_out),
                inputs={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (PLOT, rmo.FLAGS, ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv',
                                  ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/liu2014_2017/n_from_anova_p.csv',
                                  ROOT / 'results/runs/2611/261111_cnki_fig6/nie_n_explained/n_from_anova_p.csv',
                                  DIRECTION)},
                output_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (OUT / 'metadata.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    print(path, len(rows_out))


if __name__ == '__main__':
    main()
