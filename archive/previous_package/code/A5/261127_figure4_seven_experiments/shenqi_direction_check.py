"""Shenqi thesis (Li Shengzhi 2004): direction of improvement used for the x axis (normal - model) against the
direction the author states for the drug effect, for the 20 outcomes (261127).

New file. Output columns follow results/final/261112_fig6_cnki_supp/endpoint_direction_check.csv (71 outcomes of
the six earlier experiments, built by 261111_cnki_fig6/merge_direction_check.py). The statements below were read in
the full text by the session (not by an agent); each quote is asserted to be present in the cited lines.

Categories of agree_final: yes / no / not_stated (same as the 71-outcome table).
x_direction_used: the direction counted as improvement on the x axis. It is the normal direction except for the
outcome listed in shenqi.AUTHOR_DIRECTION (serum alkaline phosphatase, 261127 user decision), where it is the author's.
Run: python3 code/scripts/261127_figure4_seven_experiments/shenqi_direction_check.py
"""
import csv
from pathlib import Path

import shenqi

ROOT = Path(__file__).resolve().parents[3]
FT = 'results/runs/2611/261111_cnki_cui_like/ft/cnki_LiShengzhi2004_Shenqiwan_thesis.txt'
CELLS = ROOT / 'results/runs/2611/261111_cnki_cui_like/transcribe/cells_tr_cnki_lisz2004.csv'
EFFECTS = ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv'
OUT = Path(__file__).resolve().parent / 'tables' / 'shenqi_direction_check.csv'

RAISED = ('1905-1906', '各治疗组与模型组相比较碱性磷酸酶、睾酮、血清降钙素、骨钙、骨磷水平均有不同程度的提高',
          '각 치료 group 은 model group 과 서로 비교하여 알칼리성 인산분해효소, 테스토스테론, 혈청 칼시토닌, 골 칼슘, 골 인 수준이 모두 서로 다른 정도의 提高(높아짐)가 있다')
NOCHANGE = ('1904-1905', '各组的血清钙、血清磷未见显著性变化',
            '각 group 의 혈청 칼슘, 혈청 인은 유의한 변화가 보이지 않았다')
MECH = ('1972-1973', '肾气组、六味组组与模型组相比较，大鼠骨生物力学性能指标均有明显改善',
        '신기 group, 육미 group 은 model group 과 서로 비교하여 rat 골 생체역학 성능 지표가 모두 뚜렷한 改善(개선)이 있다')
MORPH_DOWN = ('1985-1987', '而代表骨吸收的 TRS%和代表骨形成的TFS%、AFS%、MAR、 BFR等均有明显的下降',
              '그리고 골 흡수를 대표하는 TRS% 와 골 형성을 대표하는 TFS%, AFS%, MAR, BFR 등은 모두 뚜렷한 下降(내려감)이 있다')
IHC = ('1993-1994', '大鼠骨免疫组织化学（TGF-BI、bFGF）性能指标均有明显提高',
       'rat 골 면역조직화학(TGF-β1, bFGF) 성능 지표가 모두 뚜렷한 提高(높아짐)가 있다')
# (table, endpoint): (author direction, basis, (lines, quote, literal Korean), agree, note)
READ = {
    ('表1', '左股骨 BMD'): ('up', 'drug_effect_direction_stated',
                         ('1893-1894', '与模型组比较，肾气组、六味组大鼠骨密度明显提高',
                          'model group 과 비교하여, 신기 group, 육미 group rat 골밀도가 뚜렷이 提高(높아짐)'), 'yes', ''),
    ('表2', 'CT'): ('up', 'drug_effect_direction_stated', RAISED, 'yes', '1919행도 肾气组CT、T含量均有显著提高 로 기재.'),
    ('表2', 'T'): ('up', 'drug_effect_direction_stated', RAISED, 'yes', '1919행도 肾气组CT、T含量均有显著提高 로 기재.'),
    ('表3', 's-Ca'): ('none', 'no_change_stated', NOCHANGE, 'not_stated',
                     '저자는 혈청 칼슘에 약의 방향을 서술하지 않고 개선 지표에서 제외한다(1908, 1916행 血清钙磷除外). '
                     '정상군 2.83, 모델군 2.84 로 두 군의 차이가 0.01 이다.'),
    ('表3', 's-P'): ('none', 'no_change_stated', NOCHANGE, 'not_stated',
                    '저자는 혈청 인에 약의 방향을 서술하지 않고 개선 지표에서 제외한다(1908, 1916행 血清钙磷除外).'),
    ('表3', 's-ALP'): ('up', 'drug_effect_direction_stated', RAISED, 'no',
                      '정상군 104.1, 모델군 130.5 이므로 가로축에서 정상군 방향은 감소다. 저자는 신기환군 169.8, 육미군 165.1 의 증가를 '
                      '조골세포 활성 자극으로 해석한다(2396-2398행 肾气组、六味组血清碱性磷酸酶与模型组相比，均有明显提高…说明肾气丸刺激了成骨细胞的活性). '
                      '모델군이 정상군보다 높은 점에 대한 저자 서술은 없다.'),
    ('表3', 's-ACP'): ('down', 'drug_effect_direction_stated',
                      ('1907', '酸性磷酸酶有不同程度的下降', '산성 인산분해효소는 서로 다른 정도의 下降(내려감)이 있다'), 'yes',
                      '2404행도 肾气组血清磷酸酶与模型组比较有显著性降低 로 기재.'),
    ('表4', 'Ca'): ('up', 'drug_effect_direction_stated', RAISED, 'yes', ''),
    ('表4', 'P'): ('up', 'drug_effect_direction_stated', RAISED, 'yes', ''),
    ('表5', '最大载量'): ('up', 'drug_effect_called_improvement', MECH, 'yes',
                       '저자는 방향 낱말 없이 改善 으로 기재한다. 표 5 에서 모델군이 정상군보다 낮고 신기환군·육미군이 모델군보다 높다.'),
    ('表5', '弹性模量'): ('up', 'drug_effect_called_improvement', MECH, 'yes',
                       '저자는 방향 낱말 없이 改善 으로 기재한다. 표 5 에서 모델군이 정상군보다 낮고 신기환군·육미군이 모델군보다 높다.'),
    ('表5', '最大挠度'): ('up', 'drug_effect_called_improvement', MECH, 'yes',
                       '저자는 방향 낱말 없이 改善 으로 기재한다. 표 5 에서 모델군이 정상군보다 낮고 신기환군·육미군이 모델군보다 높다.'),
    ('表6', 'TBV'): ('up', 'drug_effect_direction_stated',
                    ('1984-1985', '作为骨小梁标志的TBV%有明显的提高', '골소주의 표지인 TBV% 는 뚜렷한 提高(높아짐)가 있다'), 'yes', ''),
    ('表6', 'TRS'): ('down', 'drug_effect_direction_stated', MORPH_DOWN, 'yes', ''),
    ('表6', 'TFS'): ('down', 'drug_effect_direction_stated', MORPH_DOWN, 'yes',
                    '고찰 2398-2399행은 代表骨形成参数的TFS%显著增高 으로 기재해 표 6(모델군 13.52, 신기환군 8.31)과 결과 서술(1985-1987행)에 '
                    '맞지 않는다. 표와 결과 서술에 따라 원저자 방향을 down 으로 판정했다.'),
    ('表6', 'AFS'): ('down', 'drug_effect_direction_stated', MORPH_DOWN, 'yes', ''),
    ('表6', 'MAR'): ('down', 'drug_effect_direction_stated', MORPH_DOWN, 'yes', ''),
    ('表6', 'BFR'): ('down', 'drug_effect_direction_stated', MORPH_DOWN, 'yes', ''),
    ('表7', 'TGF-β1'): ('up', 'drug_effect_direction_stated', IHC, 'yes', ''),
    ('表7', 'bFGF'): ('up', 'drug_effect_direction_stated', IHC, 'yes', ''),
}


def main():
    text = (ROOT / FT).read_text(encoding='utf-8').split('\n')
    cells = {(c['table'], c['group'], c['endpoint']): float(c['mean'])
             for c in csv.DictReader(CELLS.open(encoding='utf-8'))}
    fav = {(r['table'], r['endpoint']): int(float(r['fav_sign']))
           for r in csv.DictReader(EFFECTS.open(encoding='utf-8')) if r['key'] == shenqi.KEY}
    assert set(READ) == set(shenqi.SPEC['endpoints']) == set(fav) and len(READ) == 20
    rows = []
    for key, (author, basis, (lines, quote, literal), agree, note) in READ.items():
        a, b = (int(v) for v in (lines.split('-') * 2)[:2])
        block = ''.join(text[a - 1:b])
        assert quote.replace(' ', '') in block.replace(' ', ''), (key, lines)
        normal, model = cells[(*key[:1], '正常组', key[1])], cells[(*key[:1], '模型组', key[1])]
        gap = 'up' if normal > model else 'down'
        assert fav[key] == (1 if gap == 'up' else -1), key          # the sign used for the x axis
        assert agree == ('yes' if author == gap else 'not_stated' if author == 'none' else 'no'), key
        rows.append(dict(panel='g', source_text=FT, table=key[0], endpoint=shenqi.SPEC['endpoints'][key][0],
                         endpoint_printed=key[1], mean_normal=normal, mean_model=model, gap_direction=gap,
                         author_direction=author, basis=basis, quote_zh=quote, quote_ko_literal=literal, line=lines,
                         agree_final=agree, verified_note=note,
                         x_direction_used='up' if shenqi.AUTHOR_DIRECTION.get(key, fav[key]) == 1 else 'down',
                         x_direction_source='author' if key in shenqi.AUTHOR_DIRECTION else 'normal-model'))
    with OUT.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for value in ('yes', 'no', 'not_stated'):
        print(value, sum(r['agree_final'] == value for r in rows), [r['endpoint_printed'] for r in rows if r['agree_final'] == value and value != 'yes'])
    print(OUT)


if __name__ == '__main__':
    main()
