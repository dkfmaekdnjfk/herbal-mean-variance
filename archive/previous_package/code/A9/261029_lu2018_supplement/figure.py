from pathlib import Path
import csv
import hashlib
import html
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'code/scripts'))
from _figstyle import apply_style, finalize, C_BLUE, C_VERM
import matplotlib.pyplot as plt

SOURCE = ROOT / 'obsidian/99_Assets/source_audits/261027_lu2018_ns_sf'
OUT = ROOT / 'results/final/261029_lu2018_supplement'
apply_style()
plt.rcParams['savefig.bbox'] = None  # preserve the physical page size
rows = list(csv.DictReader((SOURCE / 'tables_s3_s26_all_rows.csv').open(encoding='utf-8')))
summary = list(csv.DictReader((SOURCE / 'cumulative_120h_descriptive.csv').open(encoding='utf-8')))
assert len(summary) == 12

def parse_pair(text):
    return tuple(float(x.strip()) for x in text.split('±'))

curves = {}
for table in ('S19', 'S20'):
    selected = [r for r in rows if r['table'] == table]
    assert len(selected) == 9
    assert [int(r['time_h']) for r in selected] == [4,8,12,24,36,48,72,96,120]
    assert all(r['compound'] == 'Rb1' and r['matrix'] == 'feces' and r['n'] == '6' for r in selected)
    curves[table] = selected

# Verify 120 h table is unchanged from the comprehensive transcription.
for r in summary:
    for col, tab in [('before_percent',r['before_table']), ('after_percent',r['after_table'])]:
        original = [x for x in rows if x['table'] == tab and x['time_h'] == '120']
        assert len(original) == 1 and parse_pair(original[0]['cumulative_percent']) == parse_pair(r[col]), (tab,r[col])
assert curves['S20'][-1]['interval_amount_ug'] == 'ND'

fig, ax = plt.subplots(figsize=(135/25.4, 102/25.4))
for table, label, color, marker, line in [
    ('S19', 'Notoginseng fraction', C_BLUE, 'o', '-'),
    ('S20', 'Notoginseng + safflower fractions', C_VERM, 's', '--'),
]:
    rr = curves[table]
    t = [int(r['time_h']) for r in rr]
    pairs = [parse_pair(r['cumulative_percent']) for r in rr]
    ax.errorbar(t, [p[0] for p in pairs], yerr=[p[1] for p in pairs],
                color=color, marker=marker, linestyle=line, lw=1.3, markersize=4,
                capsize=2.5, elinewidth=0.8, capthick=0.8, label=label)
ax.set_xlabel('Time after administration (h)', fontsize=9)
ax.set_ylabel('Cumulative fecal Rb1 recovery\n(% of administered Rb1)', fontsize=9)
ax.set_xlim(0, 124)
ax.set_ylim(-0.18, 3.8)
ax.set_xticks([0,24,48,72,96,120])
ax.set_xticks([4,8,12,36], minor=True)
ax.tick_params(axis='x', which='minor', length=2, width=0.6)
ax.tick_params(labelsize=8, width=0.8)
ax.legend(loc='upper left', fontsize=8, frameon=False)
finalize(fig, 'Fecal Rb1 recovery after notoginseng with or without safflower.',
         'Lu et al. 2018, Tables S19–S20; mean ± SD; n = 6 rats/group.', max_frac=0.10, height_in=0.32)
fig.savefig(OUT/'rb1_time.pdf')
fig.savefig(OUT/'rb1_time.svg')
fig.savefig(OUT/'rb1_time.png', dpi=300)
plt.close(fig)

page=[]
for r in summary:
    matrix='소변' if r['matrix']=='urine' else '대변'
    base='홍화' if r['before_group']=='SF' else '삼칠'
    flag='확인 필요: '+r['consistency_flagged_tables'] if r['consistency_flagged_tables'] else '표시 없음'
    cells=[matrix,r['compound'],base,r['before_percent'],r['after_percent'],r['before_table']+' / '+r['after_table'],flag]
    page.append('<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in cells)+'</tr>')
body='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>삼칠–홍화 배설 자료: 시간별 Rb1과 성분별 결과</title><style>body{font:16px/1.7 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif;max-width:1050px;margin:36px auto;padding:0 24px;color:#20252a}h1{font-size:26px}h2{font-size:20px;margin-top:32px}img{max-width:100%;width:720px}table{width:100%;border-collapse:collapse;font-size:14px}th,td{border-bottom:1px solid #d9dfe3;text-align:left;padding:7px}th{background:#f4f6f7}a{color:#25498a}.note{background:#f3f5f7;padding:12px 16px}code{font-size:90%}</style></head><body>
<h1>삼칠–홍화: 시간별 Rb1 회수와 성분별 120시간 결과</h1><p>Lu 등(2018)의 원표를 기존 전사자료에서 재표현한 보충자료 초안이다. 새 검정이나 기존 계산의 재실행은 하지 않았다.</p>
<h2>시간별 대변 Rb1 회수</h2><p>같은 양의 삼칠 분획을 투여할 때 홍화 분획의 추가에 따라 대변에서 회수되는 Rb1의 누적 비율이 시간에 따라 어떻게 달라지는가?</p><img src="rb1_time.png" alt="투여 후 120시간까지 삼칠 분획 단독과 홍화 분획 추가군의 대변 Rb1 누적 회수율 평균과 표준편차"><p><strong>보충 그림.</strong> 수컷 쥐에게 삼칠 총사포닌 60 mg/kg 또는 삼칠 총사포닌 60 mg/kg과 홍화 총플라보노이드 50 mg/kg을 경구 투여했다. 점은 구간 종료 시점의 누적 회수율 평균, 오차막대는 동물 간 SD다(독립된 두 군, 각 n=6). 같은 군의 시간점은 같은 쥐에서 반복 수집되었다. 표의 수집 구간 종료 시점인 4·8·12·24·36·48·72·96·120시간을 표시했으며 0시간의 점은 원표에 없어 추가하지 않았다. 세로축은 투여한 Rb1 대비 대변에서 원형으로 회수된 Rb1의 비율이다. 선은 원표 시점들을 연결하며 시점 사이를 측정한 값은 아니다. 120시간 배합군의 96–120시간 구간량은 ND이지만 원표가 제시한 누적값은 표시했다. 평균 ± SD가 0 아래로 이어지는 부분은 요약 오차막대다. <a href="rb1_time.pdf">PDF</a> · <a href="rb1_time.svg">SVG</a></p>
<p>8시간의 평균은 두 군에서 비슷하지만 이후 차이가 벌어지고, 120시간의 평균과 SD는 추가군에서 더 작다. 8시간에는 오히려 추가군 SD가 더 크므로 모든 시점의 산포가 작다고 해석하지 않는다. SD는 표본 산포이며 평균 차이의 신뢰구간이 아니다.</p>
<h2>성분별 120시간 누적 회수율</h2><p>소변과 대변을 구분했으며, 값은 원표의 평균 ± SD (%), 군당 n=6이다. 단독군은 성분의 출처에 따라 삼칠 또는 홍화 분획이며, 추가군은 모두 두 분획 병용이다. 표의 각 행은 동일 동물군에서 얻은 성분별 측정이므로 독립적인 사례 수가 아니다.</p>
<table><thead><tr><th>시료</th><th>성분</th><th>단독 분획</th><th>단독 평균 ± SD</th><th>추가 후 평균 ± SD</th><th>보충표</th><th>기존 표 점검</th></tr></thead><tbody>'''+'\n'.join(page)+'''</tbody></table>
<p>‘확인 필요’는 기존 자동 점검에서 표기나 누적량의 일관성 표시가 나온 원표다. 오류 확정이 아니며, ‘표시 없음’도 정확성 보증은 아니다. 표를 인용하기 전 해당 표시를 확인한다. 원문 숫자를 임의로 수정하지 않았다. <a href="../../../obsidian/99_Assets/source_audits/261027_lu2018_ns_sf/table_consistency_flags.csv">기존 표시 목록</a></p>
<h2>논문에서의 역할</h2><p>배설 자료는 본초 분획 추가에 따라 성분의 체외 회수량과 표본 산포가 달라진다는 체내 동태 사례다. 황백–창출과 서양삼–석창포는 별도 실험의 혈중 노출 자료이고, Figure 5는 황금–황련을 추가한 뒤의 혈당·지질 반응 자료다. 각각 관측한 지표가 다르며 이 연구들 사이에서 배설 변화가 혈중 노출이나 최종 반응 변화의 원인이라고 추정할 수 없다. 같은 배합에서 흡수·배설, 혈중 노출과 최종 반응의 관계를 뒷받침할 근거가 필요하다.</p>
<p>혈중에 존재하는 성분량은 흡수·분포·대사·배설 등에 영향을 받으며 대변 내 미흡수 성분도 포함될 수 있다. 저자는 배설 감소를 흡수 증가와 관련지어 해석했지만, 이 실험은 혈중 노출이나 최종 반응을 직접 측정하지 않았다. 낮은 회수율이나 SD만으로 약효 개선·평균 효과 유지·최종 반응 variance 감소 또는 음의 공분산을 결론내리지 않는다.</p>
<h2>원문과 그림 참고</h2><p><a href="../../../obsidian/99_Assets/source_audits/261027_lu2018_ns_sf/Lu2018_PMC6321168.pdf">Lu2018 원문</a> §2.3, §3.2 및 Figure 2와 <a href="../../../obsidian/99_Assets/source_audits/261027_lu2018_ns_sf/pharmaceutics-10-00241-s001.pdf">보충표 S3–S26</a>를 확인했다. 원문 Figure 2는 같은 실험에서 시간별 누적 대변 회수율을 두 군의 선과 오차막대로 보여준다. 동일한 축과 군 비교를 참고하되, 우리 그림은 보충표 S19·S20의 인쇄값을 사용해 실제 수집 시점을 직선으로 연결했다. 원문 Figure 2의 C–E 패널 캡션에 적힌 성분명과 곡선의 종점이 본문과 보충표의 성분별 결과에 대응하지 않는 것으로 보이므로 원그림의 좌표를 분석값으로 쓰지 않았다. 원인과 정확한 패널 대응은 확인되지 않았다.</p>
<p><a href="../../../obsidian/02_Literature/Lu2018 삼칠 홍화 — 소변 대변 배설표와 연구 활용.md">문헌 노트</a> · <a href="../../../obsidian/01_Paper/Results_MeanVariance.md">혈중 노출과 Figure 5 결과 초안</a> · <a href="../../../code/scripts/261029_lu2018_supplement/README.md">제작·검수 기록</a></p></body></html>'''
(OUT/'report.html').write_text(body, encoding='utf-8')
print('18 time rows and 24 summary values matched existing transcription; report and figure created')
for p in [SOURCE/'tables_s3_s26_all_rows.csv',SOURCE/'cumulative_120h_descriptive.csv',OUT/'rb1_time.pdf']:
    print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
