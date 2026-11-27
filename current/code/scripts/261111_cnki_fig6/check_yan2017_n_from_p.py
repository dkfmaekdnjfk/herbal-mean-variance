"""도인-대황 실험(Yan Yonggang 2017)의 표 2·3 별표(*, **, ##)가 인쇄된 n=8 과 맞는지 확인한다.

이 논문은 P 값을 숫자로 인쇄하지 않고 별표만 단다(표 2·3 아래 「与模型组比较：*P＜0.05 **P＜0.01」,
「与对照组比较：##P＜0.01」). 그래서 금작근 때의 check_nie_n_from_p.py 처럼 P 를 n 으로 거꾸로 푸는 방법은
쓸 수 없다. 대신 이렇게 한다.
  1. pdftotext -bbox 의 좌표로 표 2(PDF 4쪽)·표 3(PDF 5쪽)의 모든 칸(28개 group × 지표)의 mean±SD 와
     칸 오른쪽 위 별표를 읽는다(행 수·칸 수·별표 배정을 단언으로 확인).
  2. 약물 group 을 모형 group 과, 모형 group 을 대조 group 과 두 표본 비교(통계 절 「组间比较用t检验」)해
     별표 등급(없음 / * P<0.05 / ** P<0.01)을 다시 계산한다. 방법 셋: 합동분산 t, Welch t,
     28 group 전체 MSE 를 쓰는 LSD.
  3. mean·SD 를 인쇄 자리 반올림 폭 안에서 흔들어도 인쇄된 별표 등급이 나올 수 없으면 「모순」으로 센다.
  4. n 을 4–12 로 바꿔 모순 수를 센다. 별표는 3단계뿐이라 n 을 하나로 정하지는 못하고, 인쇄된 n=8 이
     별표와 모순되지 않는지만 본다.

새 설계(본체 공유 없음). check_nie_n_from_p.py 의 「인쇄 자리 반올림 폭 안에서 흔들기」 발상과 경로 규약만 따랐다.
실행: /tmp/cui_figure_overview_env/bin/python -I code/scripts/261111_cnki_fig6/check_yan2017_n_from_p.py
"""
import csv
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[3]
PDF = ROOT / 'obsidian/99_Assets/papers/Yan2017_TaorenDahuang_RSM.pdf'
OUT = ROOT / 'results/runs/2611/261111_cnki_fig6/n_check/yan2017'

# 표(PDF 쪽) → 지표 열 이름. 열 순서는 인쇄 순서
TABLES = {'表2': (4, ['WBV 200 s-1', 'WBV 30 s-1', 'WBV 5 s-1', 'WBV 1 s-1', 'ESR', 'EAI']),
          '表3': (5, ['PT', 'APTT', 'TT', 'FIB'])}
FIG_AB = ['PS (1)', 'PS (2)', 'PS (10)', 'RRR (2)', 'PS-RRR (1:5, 6)', 'PS-RRR (2:5, 7)', 'PS-RRR (1:1, 4)', 'PS-RRR (5:1, 12)']


def words(pg):
    x = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), '-bbox', str(PDF), '-'],
                       capture_output=True, text=True, check=True).stdout
    x = re.sub(r'<!DOCTYPE[^>]*>', '', x).replace('xmlns="http://www.w3.org/1999/xhtml"', '')
    return [(float(w.get('yMin')), float(w.get('xMin')), float(w.get('xMax')), w.text or '') for w in ET.fromstring(x).iter('word')]


def norm_label(s):
    s = s.replace('∶', ':').replace(' ', '')
    m = re.fullmatch(r'(PS-RRR)(\d+):(\d+)\((\d+)\)', s)           # 표 2 의 「PS-RRR 2∶3 (3)」 인쇄 순서 오기
    if m:
        s = f'PS-RRR({m[2]}:{m[3]},{m[4]})'
    m = re.fullmatch(r'(PS|RRR)\((\d+\.?\d*)\)', s)
    if m:
        return f'{m[1]} ({m[2]})'
    m = re.fullmatch(r'PS-RRR\((\d+):(\d+),(\d+)\)', s)
    if m:
        return f'PS-RRR ({m[1]}:{m[2]}, {m[3]})'
    return {'对照': '对照', '模型': '模型'}[s]


def parse_table(name):
    pg, cols = TABLES[name]
    ws = words(pg)
    vals = [w for w in ws if '±' in w[3] and re.fullmatch(r'[\d.]+±[\d.]+\*{0,2}#{0,2}', w[3])]
    stars = [w for w in ws if re.fullmatch(r'[*#]+', w[3])]
    ys = sorted({round(v[0], 0) for v in vals})
    rows = []
    for y in sorted(ys):
        rv = sorted([v for v in vals if abs(v[0] - y) < 2.5], key=lambda v: v[1])
        if len(rv) != len(cols):
            raise AssertionError((name, y, len(rv)))
        y0 = float(np.mean([v[0] for v in rv]))
        lab = ''.join(w[3] for w in sorted(ws, key=lambda w: w[1]) if w[1] < 135 and abs(w[0] - y0) < 3)
        rows.append((norm_label(lab), y0, rv))
    assert len(rows) == 28, (name, len(rows))
    cells = {}
    for lab, y0, rv in rows:
        for c, v in zip(cols, rv):
            m = re.fullmatch(r'([\d.]+)±([\d.]+)(\*{0,2}#{0,2})', v[3])
            cells[(lab, c)] = dict(m=m[1], s=m[2], star=m[3], x1=v[2], y=y0, attached=bool(m[3]))
    ymax = max(c['y'] for c in cells.values())
    stars = [st for st in stars if st[0] < ymax + 5]        # 표 아래 각주의 ##·*·** 는 제외
    for st in stars:                       # 칸 오른쪽 위에 따로 떠 있는 별표
        best = min(cells.items(), key=lambda kv: abs(kv[1]['y'] - 2.0 - st[0]) + abs(kv[1]['x1'] - st[1]))
        k, c = best
        assert abs(c['y'] - 2.0 - st[0]) < 1.5 and abs(c['x1'] - st[1]) < 1.5, (name, st, k)
        assert not c['star'], (name, k, c['star'], st[3])
        c['star'] = st[3]
    return cells, [r[0] for r in rows], cols


def pval(m1, s1, n1, m2, s2, n2, how, mse=None, df=None):
    d = abs(m1 - m2)
    if how == 'pooled':
        sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2)
        t = d / np.sqrt(sp2 * (1 / n1 + 1 / n2))
        return 2 * stats.t.sf(t, n1 + n2 - 2)
    if how == 'welch':
        v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
        t = d / np.sqrt(v1 + v2)
        dfw = (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
        return 2 * stats.t.sf(t, dfw)
    t = d / np.sqrt(mse * (1 / n1 + 1 / n2))                       # LSD
    return 2 * stats.t.sf(t, df)


def cat(p):
    return '**' if p < 0.01 else '*' if p < 0.05 else ''


def dec(s):
    return len(s.split('.')[1]) if '.' in s else 0


def feasible(a, b, n, how, mse, df, rng, nsamp=300):
    """인쇄 자리 반올림 폭 안에서 두 칸의 mean·SD 를 흔들 때 나올 수 있는 별표 등급 집합."""
    out = set()
    ha = [0.5 * 10 ** -dec(a['m']), 0.5 * 10 ** -dec(a['s'])]
    hb = [0.5 * 10 ** -dec(b['m']), 0.5 * 10 ** -dec(b['s'])]
    base = [float(a['m']), float(a['s']), float(b['m']), float(b['s'])]
    hh = [ha[0], ha[1], hb[0], hb[1]]
    pts = [[base[i] + sg[i] * hh[i] for i in range(4)] for sg in
           ([(-1) ** (k >> i & 1) for i in range(4)] for k in range(16))]
    pts += [[base[i] + rng.uniform(-hh[i], hh[i]) for i in range(4)] for _ in range(nsamp)]
    for p in pts:
        out.add(cat(pval(p[0], max(p[1], 1e-9), n, p[2], max(p[3], 1e-9), n, how, mse, df)))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    rows = []
    summary = {}
    for tname in TABLES:
        cells, labels, cols = parse_table(tname)
        assert labels[0] == '对照' and labels[1] == '模型' and len(set(labels)) == 28, labels
        dosing = labels[2:]
        for col in cols:
            # 28 group 전체 MSE (모든 group n=8 가정, df = 224 − 28)
            mse = float(np.mean([float(cells[(l, col)]['s']) ** 2 for l in labels]))
            # 대조 vs 모형 (##)
            ctl, mod = cells[('对照', col)], cells[('模型', col)]
            assert ctl['star'] == '' and mod['star'] in ('##', ''), (tname, col, mod['star'])
            for l in dosing:
                c = cells[(l, col)]
                assert c['star'] in ('', '*', '**'), (tname, l, col, c['star'])
            for l in dosing + ['模型']:
                c = cells[(l, col)]
                ref = ctl if l == '模型' else mod
                printed = '**' if (l == '模型' and c['star'] == '##') else c['star']
                if l == '模型' and c['star'] == '':
                    printed = ''
                for n in range(4, 13):
                    r = dict(table=tname, endpoint=col, group=l, vs='对照' if l == '模型' else '模型', n_tried=n,
                             printed_star=c['star'], in_figure=int(l in FIG_AB))
                    df_lsd = 28 * (n - 1)
                    for how in ('pooled', 'welch', 'lsd'):
                        p = pval(float(c['m']), float(c['s']), n, float(ref['m']), float(ref['s']), n, how, mse, df_lsd)
                        fs = feasible(c, ref, n, how, mse, df_lsd, rng)
                        r[f'P_{how}'] = f'{p:.4g}'
                        r[f'contradict_{how}'] = int(printed not in fs)
                        rk = {'': 0, '*': 1, '**': 2}
                        r[f'dir_{how}'] = ('' if printed in fs else 'printed weaker' if rk[printed] < min(rk[x] for x in fs)
                                           else 'printed stronger')
                    rows.append(r)
    with (OUT / 'star_check.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # 요약: n 별 모순 수(전체 / 그림에 쓴 group)
    for sub, sel in (('all', lambda r: True), ('figure', lambda r: r['in_figure'] == 1)):
        for how in ('pooled', 'welch', 'lsd'):
            summary[f'{sub}_{how}'] = {n: sum(r[f'contradict_{how}'] for r in rows if r['n_tried'] == n and sel(r))
                                       for n in range(4, 13)}
        summary[f'{sub}_total'] = sum(1 for r in rows if r['n_tried'] == 8 and sel(r))
    # n=8 에서 합동분산 t 로 다시 계산한 등급(칸 값 그대로) × 인쇄된 등급 교차표
    cross = {}
    for r in rows:
        if r['n_tried'] == 8 and r['group'] != '模型':
            k = f"printed '{r['printed_star']}' / computed '{cat(float(r['P_pooled']))}'"
            cross[k] = cross.get(k, 0) + 1
    summary['n8_crosstab_dosing_vs_model_pooled'] = dict(sorted(cross.items()))
    summary['n8_model_vs_control'] = [(r['table'], r['endpoint'], r['printed_star'], r['P_pooled'])
                                      for r in rows if r['n_tried'] == 8 and r['group'] == '模型']
    for how in ('pooled', 'welch'):
        summary[f'n8_direction_{how}'] = {d: sum(1 for r in rows if r['n_tried'] == 8 and r[f'dir_{how}'] == d)
                                          for d in ('printed weaker', 'printed stronger')}
        summary[f'n8_printed_stronger_{how}'] = [(r['table'], r['endpoint'], r['group'], r['printed_star'], r[f'P_{how}'],
                                                  r['in_figure']) for r in rows
                                                 if r['n_tried'] == 8 and r[f'dir_{how}'] == 'printed stronger']
    bad8 = [(r['table'], r['endpoint'], r['group'], r['printed_star'], r['P_pooled'], r['P_welch'], r['P_lsd'])
            for r in rows if r['n_tried'] == 8 and (r['contradict_pooled'] and r['contradict_welch'] and r['contradict_lsd'])]
    summary['n8_contradict_all_three'] = bad8
    (OUT / 'star_check_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, v in summary.items():
        print(k, v)
    print(OUT)


if __name__ == '__main__':
    main()
