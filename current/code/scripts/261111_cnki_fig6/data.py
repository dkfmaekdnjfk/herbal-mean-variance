"""CNKI 새 후보의 A 대 A+B 비교를 원고 Figure 6 규격(261031_cui_target_regions)으로 그리기 위한 자료(261111b).

이 파일은 새로 썼다. 261031_cui_target_regions/data.py 는 Cui 112행 전용 검사(16쌍·n=6·네 단미군)뿐이라 본체가 남지 않는다.
그 파일에서 가져온 것: ROOT·OUT 경로 규칙, mixture_key/baseline_key 의 역할(배합 조성과 A군을 열쇠로 공유군을 찾음), write_csv.

입력: results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv (run_addon_meta_first.py 출력, 투여 전 측정·PK 제외).
- x = mean(A+B) − mean(A) (mAB − mA), y = s²(A+B)/s²(A) = (sdAB/sdA)². Cui 규격과 같은 정의, 원표 s 를 SD 로 읽음.
- 회색 영역의 방향: Cui 는 원저자의 개선 방향. 여기서는 같은 표의 정상군−모델군 방향(effects.csv fav_sign, dir_src=normal-model).
  fig6_role_compare.py 와 같은 방향이다.
- 비교 전부를 그린다(회색 칸만 고르지 않는다). Cui Figure 6 이 16쌍 × 7지표 전부를 그린 것과 같다.
용량 근거: build_cnki_inputs.py 의 PAIRS note(원문 줄 번호), transcribe/groups_*.csv.
"""
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6'
JIN, YAN, LIU, LL = ('cnki:Jin2017_DangguiHonghua_thesis', 'cnki:Yan2017_TaorenDahuang_RSM',
                     'cnki:LiuYe2014_HuangqiGegen_thesis', 'cnki:LiLei2014_Zhizibaipi_thesis')
NIE = 'cnki:Nie2022_JinquegenShenxiao_thesis'
NO_UNIT = 'unit not printed'


# ---- 배합 조성(성분별 용량) ----
def jin_mix(name):
    """GH r:s (m): 총량 m×15 g(임상 1배 총량 15 g), 当归 1배 = 10 g, 红花 1배 = 8 g (ft:2185-2189, 2741-2749)."""
    r, s, m = map(float, re.fullmatch(r'GH (\d+):(\d+) \((\d+)\)', name).groups())
    total = m * 15
    return {'DG': total * r / (r + s) / 10, 'HH': total * s / (r + s) / 8}


def yan_mix(name):
    """PS-RRR (r:s, m): 총량 m × 0.16 g/kg (表1, ft:197-209)."""
    r, s, m = map(float, re.fullmatch(r'PS-RRR \((\d+):(\d+), (\d+)\)', name).groups())
    total = m * 0.16
    return {'PS': round(total * r / (r + s), 4), 'RRR': round(total * s / (r + s), 4)}


LIU_MIX = {'黄芪葛根汤组': {'AR': 2.7, 'PLR': 1.35}, '黄芪葛根汤': {'AR': 2.7, 'PLR': 1.35}}   # 刘烨 ft:510,516-517, 2:1, 4.05 g/kg
NIE_MIX = {'A1B1': {'JQG': 3.1, 'SXJ': 12.2}}   # 聂浩坤 ft:640-641: 全方 15.3 = 金雀根 3.1 + 去金雀根方 12.2 g/kg
LL_SINGLE = {'ZZ': 2.1, 'HB': 1.3, 'GC': 0.6}   # 단미 인쇄 용량 (ft:3203,3207), 10:6:3 × 4.0 g/kg 의 반올림
LL_MIX = {'栀子黄柏组': {'ZZ': 2.1, 'HB': 1.3}, '栀子甘草组': {'ZZ': 2.1, 'GC': 0.6},
          '黄柏甘草组': {'HB': 1.3, 'GC': 0.6}, '全方组': {'ZZ': 2.1, 'HB': 1.3, 'GC': 0.6}}

# ---- A군 기호: Cui 원리(본초 = 색·모양, 낮은 용량 = 빈 기호, 높은 용량 = 채운 기호)를 그대로 쓰고,
#      용량이 셋인 본초의 중간 용량은 아래 반만 채움, 용량이 하나뿐인 A군은 채운 기호.
#      본초가 셋 이상이거나 두 味 A군이 있으면 _figstyle 의 Okabe–Ito 색을 차례로 더 쓴다.
# (herb_slot, fill) : herb_slot 0 = C_BLUE 원, 1 = C_VERM 삼각, 2 = C_GREEN 사각, 3 = C_ORANGE 마름모, 4 = C_PURPLE 오각, 5 = C_SKY 육각
SETS = [
    dict(id='zhizibaipi_lilei2014', key=LL, label='Zhizi Baipi decoction split formulas (Li Lei 2014)',
         tables=['表5-1', '表5-2', '表6-3', '表6-4'], herbs=['ZZ', 'HB', 'GC'], unit_dose='crude-herb g/kg/day',
         A={'栀子组': ('ZZ 2.1', 0, 'full'), '黄柏组': ('HB 1.3', 1, 'full'), '甘草组': ('GC 0.6', 2, 'full'),
            '栀子黄柏组': ('ZZ+HB 3.4', 3, 'full'), '栀子甘草组': ('ZZ+GC 2.7', 4, 'full'), '黄柏甘草组': ('HB+GC 1.9', 5, 'full')},
         mix=lambda g: LL_MIX[g], n='n = 8 rats/group',
         abbr='ZZ: Gardeniae Fructus; HB: Phellodendri Chinensis Cortex; GC: honey-fried Glycyrrhizae Radix. 10:6:3, full formula 4.0.',
         source='Li Lei 2014 thesis, Tables 5-1, 5-2, 6-3, 6-4.',
         endpoints={('表5-1', 'ALT'): ('Alanine aminotransferase', 'U/L'), ('表5-1', 'AST'): ('Aspartate aminotransferase', 'U/L'),
                    ('表5-1', '总胆红素'): ('Total bilirubin', 'μmol/L'), ('表5-2', '胆汁酸'): ('Total bile acids', 'μmol/L'),
                    ('表5-2', 'C3'): ('Complement C3', 'g/L'), ('表5-2', 'C4'): ('Complement C4', 'g/L'),
                    ('表6-3', 'MDA'): ('Liver MDA', 'nmol/mgprot'), ('表6-3', 'SOD'): ('Liver SOD', 'U/mgprot'),
                    ('表6-4', '权重评分'): ('Liver lesion score', 'score')}),
    dict(id='huangqi_gegen_liu2014_2017', key=LIU, label='Huangqi–Gegen decoction (Liu Ye 2014, Liu Qian 2017; same experiment)',
         tables=None, herbs=['AR', 'PLR'], unit_dose='crude-herb g/kg/day',
         A={'黄芪组': ('AR 2.7', 0, 'full'), '葛根组': ('PLR 1.35', 1, 'full')},
         mix=lambda g: LIU_MIX[g], n='n = 11 rats/group; Tables 8–9 (Liu Ye): n = 3',
         same_groups='Same groups for all outcomes (Liu Ye Tables 8–9: n = 3).',
         abbr='AR: Astragali Radix; PLR: Puerariae Lobatae Radix. Decoction 2:1, 4.05. Liu Ye Tables 4–9 and LQ: liver.',
         source='Liu Ye 2014 thesis, Tables 1, 2, 4, 6, 8, 9; Liu Qian 2017 thesis, Tables 6–8 (LQ).',
         endpoints={('表1', '治疗30d血糖'): ('Blood glucose, day 30', 'mmol/L'), ('表2', 'CHO'): ('Serum cholesterol', 'mmol/L'),
                    ('表2', 'TG'): ('Serum triglycerides', 'mmol/L'), ('表4', 'ADPN'): ('adiponectin', 'μg/L'),
                    ('表4', 'GLUT4'): ('GLUT4', 'μg/L'), ('表4', 'INS'): ('insulin', 'μg/L'),
                    ('表4', 'LEP'): ('leptin', 'μg/L'), ('表6', 'IL-12'): ('IL-12', 'ng/L'),
                    ('表6', 'IL-15'): ('IL-15', 'ng/L'),
                    ('表8', 'Adipo R2/β-actin'): ('AdipoR2 mRNA (n = 3)', 'ratio to β-actin'),
                    ('表8', 'PPARα/β-actin'): ('PPARα mRNA (n = 3)', 'ratio to β-actin'),
                    ('表9', 'Adipo R2/β-actin'): ('AdipoR2 protein (n = 3)', 'ratio to β-actin'),
                    ('表9', 'PPARα/β-actin'): ('PPARα protein (n = 3)', 'ratio to β-actin'),
                    ('刘倩表6', 'InsR'): ('LQ InsR', 'ng/mL'), ('刘倩表6', 'TNF-α'): ('LQ TNF-α', 'ng/mL'),
                    ('刘倩表7', 'AdipoR1'): ('LQ AdipoR1 mRNA', 'relative'), ('刘倩表7', 'AMPK'): ('LQ AMPK mRNA', 'relative'),
                    ('刘倩表7', 'GLUT-4'): ('LQ GLUT-4 mRNA', 'relative'), ('刘倩表8', 'p38 MAPK'): ('LQ p38 MAPK mRNA', 'relative'),
                    ('刘倩表8', 'PPARα'): ('LQ PPARα mRNA', 'relative')}),
    dict(id='taoren_dahuang_yan2017', key=YAN, label='Taoren–Dahuang (Yan Yonggang 2017)',
         tables=None, herbs=['PS', 'RRR'], unit_dose='crude-herb g/kg/day',
         A={'PS (1)': ('PS 0.16', 0, 'none'), 'PS (2)': ('PS 0.32', 0, 'bottom'), 'PS (10)': ('PS 1.6', 0, 'full'),
            'RRR (2)': ('RRR 0.32', 1, 'full')},
         mix=yan_mix, n='n = 8 rats/group',
         abbr='PS: Persicae Semen; RRR: Rhei Radix et Rhizoma. Mixtures: PS-RRR (ratio, total in 0.16 g/kg units).',
         source='Yan Yonggang et al. 2017, Tables 2–3.',
         endpoints={('表2', 'WBV 200 s-1'): ('Blood viscosity, 200 s$^{-1}$', 'mPa·s'), ('表2', 'WBV 30 s-1'): ('Blood viscosity, 30 s$^{-1}$', 'mPa·s'),
                    ('表2', 'WBV 5 s-1'): ('Blood viscosity, 5 s$^{-1}$', 'mPa·s'), ('表2', 'WBV 1 s-1'): ('Blood viscosity, 1 s$^{-1}$', 'mPa·s'),
                    ('表2', 'ESR'): ('Sedimentation rate', 'mm'), ('表2', 'EAI'): ('RBC aggregation index', '%'),
                    ('表3', 'PT'): ('Prothrombin time', 's'), ('表3', 'APTT'): ('APTT', 's'), ('表3', 'TT'): ('Thrombin time', 's'),
                    ('表3', 'FIB'): ('Fibrinogen', 'mg/L')}),
    dict(id='danggui_honghua_jin2017_rat', key=JIN, label='Danggui–Honghua, rat blood stasis (Jin Yi 2017)',
         tables=['表2-1-1'], herbs=['DG', 'HH'], unit_dose='multiples of clinical-equivalent dose',
         A={'DG 2': ('DG 2×', 0, 'none'), 'DG 4': ('DG 4×', 0, 'full'), 'HH6': ('HH 6×', 1, 'none'), 'HH10': ('HH 10×', 1, 'full')},
         mix=jin_mix, n='n = 8 rats/group',
         abbr='DG: Angelicae Sinensis Radix (1× = 10 g); HH: Carthami Flos (1× = 8 g); GH r:s (m): total m × 15 g.',
         source='Jin Yi 2017 thesis, Table 2-1-1.',
         endpoints={('表2-1-1', 'WBV 200 s-1'): ('Blood viscosity, 200 s$^{-1}$', 'mPa·s'), ('表2-1-1', 'WBV 30 s-1'): ('Blood viscosity, 30 s$^{-1}$', 'mPa·s'),
                    ('表2-1-1', 'WBV 5 s-1'): ('Blood viscosity, 5 s$^{-1}$', 'mPa·s'), ('表2-1-1', 'WBV 1 s-1'): ('Blood viscosity, 1 s$^{-1}$', 'mPa·s'),
                    ('表2-1-1', 'PV (200 s-1)'): ('Plasma viscosity, 200 s$^{-1}$', 'mPa·s'), ('表2-1-1', 'ESR'): ('Sedimentation rate', 'mm/h'),
                    ('表2-1-1', 'HCT'): ('Haematocrit', 'L/L'), ('表2-1-1', 'WBRVH'): ('Reduced viscosity, high shear', NO_UNIT),
                    ('表2-1-1', 'WBRVL'): ('Reduced viscosity, low shear', NO_UNIT)}),
    dict(id='danggui_honghua_jin2017_mouse', key=JIN, label='Danggui–Honghua, mouse blood deficiency (Jin Yi 2017)',
         tables=['表2-2-1'], herbs=['DG', 'HH'], unit_dose='multiples of clinical-equivalent dose',
         A={'DG1': ('DG 1×', 0, 'none'), 'DG2': ('DG 2×', 0, 'full')},
         mix=jin_mix, n='n = 8 mice/group',
         abbr='DG: Angelicae Sinensis Radix (1× = 10 g); HH: Carthami Flos (1× = 8 g); GH r:s (m): total m × 15 g.',
         source='Jin Yi 2017 thesis, Table 2-2-1; units from methods.',
         endpoints={('表2-2-1', 'WBC'): ('White blood cells', '10$^{9}$/L'), ('表2-2-1', 'RBC'): ('Red blood cells', '10$^{12}$/L'),
                    ('表2-2-1', 'HGB'): ('Haemoglobin', 'g/L'), ('表2-2-1', 'SI'): ('Spleen index', 'mg/g'),
                    ('表2-2-1', 'TI'): ('Thymus index', 'mg/g'), ('表2-2-1', 'PC'): ('Platelets', '10$^{9}$/L'),
                    ('表2-2-1', 'HCT'): ('Haematocrit', '%'), ('表2-2-1', 'LC'): ('Lymphocytes', '10$^{9}$/L')}),
    dict(id='jinquegen_shenxiao_nie2022', key=NIE, label='Jinquegen in Shenxiao Tongluo formula, diabetic kidney rats (Nie Haokun 2022)',
         tables=None, herbs=['JQG', 'SXJ'], unit_dose='crude-herb g/kg/day',
         A={'A1B0': ('JQG 3.1', 0, 'full'), 'A0B1': ('SXJ 12.2', 1, 'full')},
         mix=lambda g: NIE_MIX[g], n='n = 7 rats/group; IHC n = 10, Western n = 4, PCR n = 8 as printed',
         same_groups='Same groups for all outcomes (n as printed per table).',
         abbr='JQG: Caraganae Sinicae Radix; SXJ: Shenxiao Tongluo formula without JQG. Full formula 15.3. Weeks: after treatment start.',
         source='Nie Haokun 2022 thesis, Tables 2–5, 7, 9, 11.',
         endpoints={('表2', '体重 After 4W'): ('Body weight, week 4', 'g'), ('表2', '体重 After 8W'): ('Body weight, week 8', 'g'),
                    ('表3', 'FBG After 4W'): ('Fasting glucose, week 4', 'mmol/L'), ('表3', 'FBG After 8W'): ('Fasting glucose, week 8', 'mmol/L'),
                    ('表4', 'U-mAlb After 4W'): ('Urine microalbumin, week 4', 'μg/mL'), ('表4', 'U-mAlb After 8W'): ('Urine microalbumin, week 8', 'μg/mL'),
                    ('表5', 'BUN'): ('Blood urea nitrogen', 'mmol/L'), ('表5', 'Scr'): ('Serum creatinine', 'μmol/L'),
                    ('表7', 'CD68'): ('Kidney CD68 (IHC)', NO_UNIT), ('表7', 'iNOS'): ('Kidney iNOS (IHC)', NO_UNIT),
                    ('表9', 'p-p38MAPK/p38MAPK'): ('p-p38 MAPK / p38 MAPK', 'ratio'), ('表9', 'OPN/β-actin'): ('OPN protein', 'ratio to β-actin'),
                    ('表9', 'TGF-β1/β-actin'): ('TGF-β1 protein', 'ratio to β-actin'),
                    ('表11', 'OPN mRNA 相对表达量'): ('OPN mRNA', 'relative'), ('表11', 'TGF-β1 mRNA 相对表达量'): ('TGF-β1 mRNA', 'relative')}),
]


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def mixture_key(row, spec):
    mix = spec['mix'](row['group_AB'])
    return tuple(round(mix.get(h, 0.0), 4) for h in spec['herbs'])


def baseline_key(row):
    return row['group_A']


def load_set(spec):
    rows = [r for r in read_csv(SOURCE) if r['key'] == spec['key'] and r['layer'] != 'PK' and r['pre_treat'] == '0'
            and (spec['tables'] is None or r['table'] in spec['tables'])]
    assert rows, spec['id']
    assert all(r['fav_sign'] in ('1', '-1', '1.0', '-1.0') and r['dir_src'] == 'normal-model' for r in rows)
    assert {(r['table'], r['endpoint']) for r in rows} == set(spec['endpoints']), spec['id']
    assert {r['group_A'] for r in rows} == set(spec['A']), spec['id']
    for r in rows:
        r['mean_difference'] = float(r['mAB']) - float(r['mA'])
        r['variance_ratio'] = (float(r['sdAB']) / float(r['sdA'])) ** 2
        r['favorable_sign'] = int(float(r['fav_sign']))
        # A 의 용량이 A+B 안에서 같다는 점검(같은 A량 규칙). 두 味 A군은 성분별로 본다.
        mix = spec['mix'](r['group_AB'])
        a_name = spec['A'][r['group_A']][0]
        herbs_a = a_name.split()[0].split('+')
        if spec['key'] == LL:
            for h in herbs_a:
                assert abs(mix[h] - LL_SINGLE[h]) < 1e-9, (r['group_A'], r['group_AB'])
        elif spec['key'] == JIN:
            want = float(a_name.split()[1].rstrip('×'))
            assert abs(mix[herbs_a[0]] - want) < 1e-9, (r['group_A'], r['group_AB'], mix)
        else:
            want = float(a_name.split()[1])
            assert abs(mix[herbs_a[0]] - want) < 1e-9, (r['group_A'], r['group_AB'], mix)
    pairs = {(baseline_key(r), mixture_key(r, spec)) for r in rows}
    mixtures = sorted({mixture_key(r, spec) for r in rows})
    shared = [m for m in mixtures if sum(p[1] == m for p in pairs) > 1]
    shared_ids = {m: i + 1 for i, m in enumerate(shared)}
    for r in rows:
        r['shared_id'] = shared_ids.get(mixture_key(r, spec), '')
    # 지표 순서: SETS 의 endpoints 순서 = 원표 인쇄 열 순서(金益 쥐 pages_hi/jin_p50-050.png, 생쥐 pages/…/p-058.png 머리줄,
    # 나머지는 표 제목의 지표 순서·전사표 순서). 金益 쥐 표는 전사표 행 순서가 행 단위 OCR 보정으로 섞여 있어 쓰지 않는다.
    order = list(spec['endpoints'])
    return rows, order, pairs, shared_ids, hashlib.sha256(SOURCE.read_bytes()).hexdigest()


def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
