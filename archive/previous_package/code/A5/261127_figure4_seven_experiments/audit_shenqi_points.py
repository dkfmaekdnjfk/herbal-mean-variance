"""신기환 분해방 실험(Li Shengzhi 2004)의 비교 40개에 261111b 의 점 점검을 같은 기준으로 적용한다 (261127).

261111_cnki_fig6/audit_points.py 를 cp 한 뒤 입력만 바꿨다. 기준(ROUND_FACTOR, CV_FACTOR, TOL)과 계산식은 그대로다.
바꾼 것: (1) 전사표는 cells_tr_cnki_lisz2004.csv 하나만 읽는다. (2) 그린 점은 fig6_*_plot_data.csv 대신
cnki_run/effects.csv 의 신기환 40행에서 data.py:158-160 과 같은 식으로 만든다. (3) 분산 비를 tables/shenqi_rows.csv 와 대조한다.
(4) 출력은 이 폴더의 tables/ 에 둔다. 아래는 원본의 설명이다.


두 질문을 점마다 묻는다. 기준은 결과를 보기 전에 정했다.
1. 반올림: 원표에 인쇄된 산포(s)는 마지막 자리 ±0.5 칸 안의 어떤 값이든 될 수 있다.
   그 범위로 분산비 s²(A+B)/s²(A)의 가능 구간 [lo, hi]를 구하고, hi/lo > 4 (세로축 눈금 한 칸)이면
   「반올림 결정」으로 표시한다. 회색 칸(평균 개선 쪽이면서 분산비<1)의 점은 hi > 1 이면
   「회색 칸 보장 안 됨」으로 따로 센다.
   [261111b 22:50경 외부 검토 반영] hi 가 정확히 1 인 경계 접촉(인쇄 SD 가 한 자리 차이, 예 0.013 대 0.012)은
   부동소수점 때문에 hi > 1 판정이 갈렸다(CD68 만 잡히고 PT·FIB·C3 는 빠짐). 허용오차 TOL 로 「경계 접촉」을 따로 센다.
   또 이 구간은 산포의 반올림만 다룬다. 가로축 부호(평균 차이의 부호)가 평균의 인쇄 반올림으로 뒤집힐 수 있는지
   (|평균 차이| ≤ 두 평균의 반 칸 합)를 따로 표시한다. 기준 셋은 그대로이고 열만 더했다.
2. 단일 칸 극단값: 같은 표·같은 지표의 모든 군에서 변동계수(s/평균)의 중앙값을 구하고,
   A 또는 A+B 군의 변동계수가 중앙값의 3배 초과 또는 1/3 미만이면 「단일 칸 극단」으로 표시한다.
   산포가 0이면 극단으로 본다.
입력: results/runs/2611/261111_cnki_fig6/*_plot_data.csv (그린 점), 전사표 cells_tr_cnki_*.csv (인쇄 자릿수).
출력: results/runs/2611/261111_cnki_fig6/point_audit/{point_flags.csv, set_summary.csv, endpoint_summary.csv}
그림 판독 없음 — 원표 숫자만 쓴다.
"""
import csv
import glob
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '261111_addon_meta_first'))
from run_addon_meta_first import num  # noqa: E402  인쇄 문자열 → 수 (깨진 칸은 None)

sys.path.insert(0, str(HERE))
import shenqi  # noqa: E402  AUTHOR_DIRECTION: serum ALP follows the author's improvement direction (261127)

ROOT = Path(__file__).resolve().parents[3]
FIG = ROOT / 'results/runs/2611/261111_cnki_fig6'
TR = ROOT / 'results/runs/2611/261111_cnki_cui_like/transcribe'
OUT = HERE / 'tables'
KEY = 'cnki:LiShengzhi2004_Shenqiwan_thesis'
EFFECTS = ROOT / 'results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv'
ROUND_FACTOR = 4.0
CV_FACTOR = 3.0
TOL = 1e-9  # 분산비 1 경계의 등호 판정 허용오차


def read(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def half_unit(text):
    text = text.strip()
    return 0.5 * 10 ** -(len(text.split('.')[1]) if '.' in text else 0)


# 전사표: (표, 군, 지표) -> 인쇄된 평균·산포 문자열. 표 이름은 문서 안에서 유일하다(刘倩 표는 「刘倩」 접두).
cells = {}
columns = defaultdict(list)
for path in glob.glob(str(TR / 'cells_tr_cnki_lisz2004.csv')):
    for c in read(path):
        k = (c['table'], c['group'], c['endpoint'])
        assert k not in cells or cells[k] == (c['mean'], c['disp']), k
        cells[k] = (c['mean'], c['disp'])
        m, d = num(c['mean']), num(c['disp'])
        if m and d is not None and m > 0:
            columns[(c['table'], c['endpoint'])].append(d / m)

rows_out = []
drawn = {(r['table'], r['endpoint'], r['group_A']): float(r['variance_ratio']) for r in read(OUT / 'shenqi_rows.csv')}
for figset in ['shenqi_lishengzhi2004']:
    for r in [r for r in read(EFFECTS) if r['key'] == KEY]:
        r['mean_difference'] = float(r['mAB']) - float(r['mA'])                    # data.py:158
        r['variance_ratio'] = (float(r['sdAB']) / float(r['sdA'])) ** 2            # data.py:159
        r['favorable_sign'] = int(float(r['fav_sign']))                            # data.py:160
        r['favorable_sign'] = shenqi.AUTHOR_DIRECTION.get((r['table'], r['endpoint']), r['favorable_sign'])
        assert abs(r['variance_ratio'] - drawn[(r['table'], r['endpoint'], r['group_A'])]) < 1e-12
        tA = cells[(r['table'], r['group_A'], r['endpoint'])]
        tB = cells[(r['table'], r['group_AB'], r['endpoint'])]
        sA, sB = num(tA[1]), num(tB[1])
        assert sA is not None and sB is not None, (tA, tB)
        # SEM 을 SD 로 바꾼 칸(sem_converted=1)도 같은 n 배수라 비의 구간 폭은 인쇄 자릿수가 정한다.
        scale = (float(r['sdAB']) / float(r['sdA'])) / (sB / sA) if sA and sB else 1.0
        hA, hB = half_unit(tA[1]), half_unit(tB[1])
        lo = (max(sB - hB, 0) / (sA + hA)) ** 2 * scale ** 2
        hi = ((sB + hB) / max(sA - hA, 1e-12)) ** 2 * scale ** 2 if sA - hA > 0 else math.inf
        vr = float(r['variance_ratio'])
        fav = float(r['favorable_sign'])
        md = float(r['mean_difference'])
        gray = vr < 1 and md * fav > 0
        mean_half = half_unit(tA[0]) + half_unit(tB[0])
        med = statistics.median(columns[(r['table'], r['endpoint'])])
        # 평균은 그림에 쓴 값(effects.csv, 깨진 OCR 칸은 거기서 원표 대조로 고침)을 쓴다.
        cvA, cvB = sA / float(r['mA']), sB / float(r['mAB'])
        extreme = [g for g, cv in (('A', cvA), ('A+B', cvB))
                   if cv == 0 or cv > CV_FACTOR * med or cv < med / CV_FACTOR]
        rows_out.append({
            'set': figset, 'table': r['table'], 'endpoint': r['endpoint'], 'nA': r['nA'], 'nAB': r['nAB'],
            'group_A': r['group_A'], 'group_AB': r['group_AB'],
            'printed_A': f'{tA[0]}±{tA[1]}', 'printed_AB': f'{tB[0]}±{tB[1]}',
            'variance_ratio': round(vr, 4), 'vr_lo': round(lo, 4),
            'vr_hi': ('inf' if hi == math.inf else round(hi, 4)),
            'round_span': ('inf' if hi == math.inf or lo == 0 else round(hi / lo, 2)),
            'round_flag': int(lo == 0 or hi / lo > ROUND_FACTOR),
            'gray': int(gray), 'gray_not_secured': int(gray and hi > 1 + TOL),
            'gray_touch_boundary': int(gray and abs(hi - 1) <= TOL),
            'mean_sign_by_rounding': int(abs(md) <= mean_half + TOL),
            'cv_A': round(cvA, 4), 'cv_AB': round(cvB, 4), 'cv_median_column': round(med, 4),
            'extreme_flag': int(bool(extreme)), 'extreme_groups': '+'.join(extreme),
        })

with open(OUT / 'shenqi_point_flags.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)


def summarize(keyf, name):
    groups = defaultdict(list)
    for r in rows_out:
        groups[keyf(r)].append(r)
    out = []
    for k, rs in groups.items():
        g = [r for r in rs if r['gray']]
        out.append({
            'group': k, 'points': len(rs),
            'round_flag': sum(r['round_flag'] for r in rs),
            'extreme_flag': sum(r['extreme_flag'] for r in rs),
            'either': sum(r['round_flag'] or r['extreme_flag'] for r in rs),
            'gray_points': len(g),
            'gray_round_or_extreme': sum(r['round_flag'] or r['extreme_flag'] for r in g),
            'gray_not_secured_by_rounding': sum(r['gray_not_secured'] for r in g),
            'gray_touch_boundary': sum(r['gray_touch_boundary'] for r in g),
            'gray_mean_sign_by_rounding': sum(r['mean_sign_by_rounding'] for r in g),
            'mean_sign_by_rounding': sum(r['mean_sign_by_rounding'] for r in rs),
        })
    with open(OUT / name, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


for row in summarize(lambda r: r['set'], 'shenqi_point_summary.csv'):
    print(row)
summarize(lambda r: f"{r['set']}|{r['table']}|{r['endpoint']}", 'shenqi_point_summary_by_endpoint.csv')
print(len(rows_out), 'points')
