"""Render saved selection results with full methods; no scientific fitting."""
import argparse
import ast
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
import json
from pathlib import Path
import re
import pandas as pd
from lxml import html
from selection import ROOT, HERE, import_file, AUDIT_PATH
from run_analysis import DEFAULT, sha

TOOLS = import_file('lianhua_report_tools', ROOT/'code/scripts/261018_lianhua_pair/report_tools.py')
NAV = import_file('lianhua_report_navigation', ROOT/'code/scripts/261018_lianhua_pair/report_navigation.py')


def pct(count, total=2000):
    return f'{100*count/total:.2f}%'


def fmt(value):
    return f'{value:,.2f}' if value is not None else '해당 없음'


def span(d):
    return f"{fmt(d['median'])} [{fmt(d['q025'])}, {fmt(d['q975'])}]"


def build(output):
    summary = json.loads((output/'summary.json').read_text())
    meta = json.loads((output/'analysis_metadata.json').read_text())
    plan = json.loads((output/'analysis_plan.json').read_text())
    check = json.loads((output/'verification.json').read_text())
    candidates = pd.read_csv(output/'candidate_summary.csv')
    main, removed = (summary[k] for k in ['all_40', 'remove_S40_same_partitions'])
    title = '연화청온 성분쌍의 선정과 분리 평가'
    target = output/'report.html'
    sections = []

    def add(identifier, heading, paragraphs=(), frame=None, caption='', level=2):
        sections.append(dict(id=identifier, heading=heading, paragraphs=list(paragraphs),
                             frame=frame, caption=caption, level=level))

    add('overview', '1. 개요·주요 결과', [
        f"학습 batch에서 고른 음의 성분쌍 항은 평가 자료의 {main['selected_negative_test_count']}/2,000회({pct(main['selected_negative_test_count'])})에서 음의 방향을 유지했다. 기존 후보 forsythoside A–isochlorogenic acid B는 627회(31.35%)로 가장 자주 선정됐지만 후보는 자료 구성에 따라 바뀌었다. 이 두 결과는 상쇄 후보의 유지와 후보 순위의 변동을 함께 보여준다.",
        f"기존 후보를 모든 분할에 고정하면 평가 항은 {main['fixed_negative_test_count']}/2,000회({pct(main['fixed_negative_test_count'])}) 음수였다. 전체 21쌍 합이 음수인 평가는 {main['all_pairs_negative_test_count']}/2,000회({pct(main['all_pairs_negative_test_count'])})였다. 특정 쌍의 상쇄 기여가 처방 전체의 공변동에 의한 variance 감소와 같은 결론이 아님을 확인했다.",
        '이번 분석은 제조 batch에서 상쇄 후보를 찾는 과정의 자료 의존성을 평가한다. 기존량 유지 본초 추가의 평균·최종 반응 variance를 다루는 논문에서, 어떤 성분 관계를 후속 실측 비교의 후보로 지목할지 구체화한다. 관측 단위는 같은 제품의 제조 batch이며 본초 추가 전후 실험과 역할이 다르다.'
    ])
    add('methods', '2. Methods')
    add('inputs', '2.1. 원문·관측 단위와 입력', [
        'Zhou2021의 한 제조사 연화청온캡슐 40개 batch를 사용했다. 공식 보충 Table S3의 7종 성분 함량 280개(mg/g)와 본문 Table 3의 COX-2 억제 potency PT 40개(U/µg)를 batch 번호 S01–S40으로 연결했다. 기존 원표 파서를 재사용해 공식 DOCX·XML을 읽고 보존 전사표와 전수 대조했다. 원문 효소 억제율의 3회 측정은 batch 수를 늘리는 독립 표본으로 사용하지 않았다.',
        '제품 함량은 60% 메탄올 추출로, 효소시험은 별도의 DMSO 시험액으로 측정됐다. 제품의 함량과 약리 반응이 대응하지만 시험액의 실제 7종 농도를 측정한 자료는 아니다. S40은 원문에서 potency 기준을 1000 U/µg로 정한 시료다. S05·S27의 R×1000과 인쇄 PT 불일치는 기존 기록대로 유지하고 인쇄 PT를 사용했다.',
        f"기존 후보와 결과를 알고 설계한 후속 분석이다. 새 분할 생성·적합 전 {plan['locked_at']}에 계획을 고정했다. 계획 SHA-256은 {meta['plan_sha256']}이다. 새 분할 결과를 보고 α·분할·선정 규칙을 조정하지 않았다."
    ], level=3)
    add('split-design', '2.2. 분할과 S40 대응 조건', [
        'S01–S40의 번호만으로 PCG64(seed=20261101)를 사용해 중복 없는 비순서 20/20 분할 1,000개를 생성했다. 각 절반의 역할을 바꿔 학습 20개·평가 20개의 2,000회 평가를 수행했다. 함량·반응은 같은 batch 행으로 이동한다. 모든 batch는 학습과 평가에 각각 1,000회 사용된다.',
        'S40 민감도 조건에서는 같은 분할의 S40이 있는 쪽에서 그 행만 제거했다. 학습/평가 수는 19/20 또는 20/19다. S40 포함 여부 외의 행 배정은 대응되지만 학습 또는 평가 크기도 한 행 달라진다. 이 제거는 원문 S40 공통 기준의 측정 오차를 제거하지 않는다. 두 조건을 합쳐 새 적합은 총 4,000개다.'
    ], level=3)
    add('selection', '2.3. 학습 모형과 선정 규칙', [
        '기존 model_audit.py의 fit 함수를 import했다. 학습 자료에서 절편을 제거하고 각 성분을 학습 표본 SD(ddof=1)로 표준화한 뒤 α=1의 ridge 확장 최소제곱을 적합했다. coefficients는 원 mg/g 척도로 환산했다. α를 탐색하거나 평가 자료의 평균·SD·반응을 학습에 사용하지 않았다.',
        '성분 i와 j의 학습 항은 2βᵢβⱼCov학습(Cᵢ,Cⱼ)다. β는 학습 모형의 regression coefficient, C는 제품 성분 함량이고 covariance의 분모는 n학습−1이다. 항의 단위는 (U/µg)²다. 7종의 모든 21쌍 중 엄격히 음수인 항의 최솟값을 후보로 고른다. 정확한 동률은 원표 성분 열 순서의 i, j 순으로 처리한다. 음수 항이 없으면 후보 없음으로 남긴다. 기존 후보의 번호는 선정에 사용하지 않는다.'
    ], level=3)
    add('evaluation', '2.4. 평가량·실측 반응과 불확실성', [
        '선정한 성분쌍과 학습 coefficients를 고정하고 평가 batch의 함량 covariance를 대입해 같은 항을 계산했다. 평가 자료에서 항이 음수이면 그 학습 모형 안에서 두 성분 기여의 합이 대각 항만의 합보다 작은 variance를 갖는다. 평가 반응 y는 이 항의 선정·계산에 들어가지 않고 prediction error와 실측 반응 variance의 평가에 사용한다. 따라서 음수 빈도는 고정한 반응 기울기 아래 함량 공변동 기여의 유지이며, 평가 자료에서 두 성분의 실제 효과 방향을 별도로 확인한 빈도가 아니다.',
        '크기 비교를 위해 두 성분의 합 prediction variance를 βᵢ²Var평가(Cᵢ)+βⱼ²Var평가(Cⱼ)로 나눴다. 이는 같은 coefficients·성분별 variance에서 covariance를 0으로 둔 계산 기준과의 비율이다. 본초 추가 전후의 variance 비 또는 실제로 제조한 다른 처방과의 비교가 아니다.',
        '전체 모형은 평가 자료에서 대각 항 합과 21쌍 항 합을 더해 predicted variance를 계산했다. 실측 potency variance는 predicted variance+residual variance+2Cov(prediction,residual)로 대조했다. 평가 자료의 마지막 covariance를 0으로 놓지 않았다. prediction은 학습 절편·평균·coefficients로 구하고 평가 제곱오차합을 학습 반응 평균을 사용한 기준과 비교했다. Q²는 1에서 모든 평가의 모형 제곱오차합/기준 제곱오차합을 뺀 값이고, RMSE는 모형 제곱오차합을 모든 평가 batch 수의 합으로 나눈 뒤 제곱근을 취한 값이다. 반복해서 평가된 batch도 각 분할의 prediction error 계산에 들어가며 독립 표본 수를 늘리지 않는다.',
        '모든 분할을 요약한다. 후보별 빈도, 평가 항·크기 비의 중앙값과 2.5–97.5 백분위, 기존 후보를 고정한 결과, S40의 원래 배정 쪽별 결과를 보존했다. 이 범위는 동일한 40개 batch를 재사용하는 분할 분포이며 신뢰구간이 아니다. p-value나 독립 검증 2,000회의 확률 검정을 계산하지 않았다. 동일 제조사·표본 범위의 내부 평가이며 시간 순서·새 제조사 외부 검증을 수행한 것은 아니다.'
    ], level=3)
    add('results', '3. Results')
    rows = []
    for label, d in [('40개 batch', main), ('대응 S40 제거', removed)]:
        rows.append(dict(condition=label, selected=f"{d['original_selected_count']}/2,000 ({pct(d['original_selected_count'])})",
                         maintained=f"{d['selected_negative_test_count']}/2,000 ({pct(d['selected_negative_test_count'])})",
                         fixed=f"{d['fixed_negative_test_count']}/2,000 ({pct(d['fixed_negative_test_count'])})",
                         whole=f"{d['all_pairs_negative_test_count']}/2,000 ({pct(d['all_pairs_negative_test_count'])})"))
    add('selection-results', '3.1. 후보 선정과 평가의 방향', [
        '두 조건 모두 후보 없음은 0회였다. 표 1의 기존 후보 선정 빈도와 고정 후보의 음수 빈도는 다른 분모의 질문이다. 기존 후보가 1위로 선정된 주 조건 627회만 따로 보면 평가에서 462회(73.68%)가 음수였다. 83.50%는 기존 후보의 선정 여부와 관계없이 모든 2,000개 분할에 그 쌍을 고정한 값이다. 이 고정 후보 값은 이미 알려진 후보의 참고 평가이며, 후보 선정까지 포함한 절차 전체의 71.65%를 대신하지 않는다.',
        '후보는 21쌍 모두에서 한 번 이상 선정됐다. 기존 후보의 선정 빈도가 가장 높았고, rutin–phillyrin과 rutin–caffeic acid가 뒤를 이었다. 이 결과는 기존 후보의 근거를 유지하면서 단일 쌍에 고정한 후속 연구보다 다른 후보 관계도 비교할 이유를 제공한다.'
    ], pd.DataFrame(rows).rename(columns={'condition':'조건','selected':'기존 후보 선정','maintained':'선정 후보 평가 항 음수','fixed':'고정 기존 후보 평가 항 음수','whole':'전체 21쌍 합 음수'}),
        '표 1. 선정과 음의 평가 항. 빈도는 반복 분할의 기술 요약이다.', level=3)
    sizes = []
    for label, d in [('40개 batch', main), ('대응 S40 제거', removed)]:
        sizes.append({'조건':label, '선정 후보 학습 항':span(d['selected_train_term']),
                      '선정 후보 평가 항':span(d['selected_test_term']),
                      '평가 쌍 variance 비':span(d['selected_test_pair_ratio']),
                      '평가 전체 21쌍 합':span(d['all_pair_sum'])})
    add('magnitude-results', '3.2. 항의 크기와 전체 반응', [
        '학습에서 가장 음수인 쌍을 선택했으므로 학습 항의 크기에는 선정의 영향이 포함된다. 주 조건의 선정 후보 중앙값은 학습 −3,795.09에서 평가 −1,369.53 (U/µg)²로 작아졌고 평가 범위에는 양의 항도 나타났다. 학습 자료의 최솟값을 그대로 미사용 batch의 상쇄 크기로 제시하면 과장될 수 있다.',
        '평가 쌍의 variance 비 중앙값은 0.8994였다. 같은 coefficients와 두 성분의 개별 variance를 유지한 계산에서, covariance를 반영한 두 성분 기여 합의 variance가 대각 항 합보다 작은 분할이 우세했다. 전체 21쌍 합의 중앙값은 +6,557.00 (U/µg)²다. 개별 음의 기여와 전체 공변동의 증가 기여가 함께 존재한다.'
    ], pd.DataFrame(sizes), '표 2. 중앙값 [2.5–97.5 백분위]. 항의 단위는 (U/µg)², 비는 무차원이다. 신뢰구간이 아니다.', level=3)
    add('prediction-results', '3.3. 실측 potency와 S40', [
        f"7종 성분 모형은 평가 오차가 학습 평균 기준보다 작은 분할이 {main['prediction_better_than_mean_count']}/2,000회({pct(main['prediction_better_than_mean_count'])})였고, 반복 평가 오차제곱합을 합한 Q²는 {main['prediction_Q2_vs_mean']:.4f}, RMSE는 {main['prediction_RMSE']:.2f} U/µg였다. 이는 평균 기준보다 오차제곱합이 약 {100*main['prediction_Q2_vs_mean']:.1f}% 작은 결과이며 특정 후보 한 쌍만의 설명력은 아니다.",
        f"S40 제거 후 선정 후보의 음수 빈도는 {pct(removed['selected_negative_test_count'])}, 고정 후보는 {pct(removed['fixed_negative_test_count'])}였다. 동일 배정에서 후보가 바뀐 경우는 {summary['paired_S40_change']['selected_pair_changed_count']}/2,000회였다. Q²는 {removed['prediction_Q2_vs_mean']:.4f}였다. S40 한 행을 제외해도 후보의 음의 기여가 우세한 양상은 유지됐으며, 원래 기준시료의 공통 측정 오차는 이 분석의 평가 범위에 남는다."
    ], level=3)
    add('interpretation', '4. 중심 주장에 더하는 근거', [
        '제조 batch의 성분 관계를 이용하면, 처방 안에서 반응 변동을 서로 줄이는 모형상의 후보를 찾고 선정과 분리한 자료에서 그 기여를 평가할 수 있다. 기존 후보는 가장 자주 선정되고 고정 평가에서도 음의 방향이 우세해 후속 실측 후보로 유지할 근거가 있다. 새 후보들이 나타나는 결과도 함께 제시해 후보 선정의 자료 의존성을 구체화했다.',
        '이 후보들은 제품 함량과 완성 처방의 COX-2 억제 potency로 추정한 조건부 관계다. 다른 성분·미측정 성분·시험액 농도와 반응 함수의 영향이 coefficients에 포함될 수 있다. 특히 일부 다른 쌍이 선정된 분할에서 평가 항이 모두 음수였다는 결과는 그 분할의 고정 coefficients와 함량 관계에 대한 결과다. 해당 성분을 따로 조절해 반응을 확인한 결과로 확대하지 않는다.',
        '논문에서는 황금–황련의 실제 추가 비교가 평균·산포의 공동 변화를 제시하고, 이번 batch 분석은 성분 관계를 기전 후보로 좁힐 근거를 보탠다. 일반 조건과 가상 모형은 그 관계가 어떤 조건에서 최종 반응 variance 감소로 이어지는지 설명한다. 서로 다른 연구를 하나의 실측 인과 경로로 합치지 않으면서, 배합의 평균 효과와 반응 변동을 함께 평가할 구체적인 후속 대상을 제시할 수 있다.'
    ])
    code_rows = []
    for p in [HERE/'selection.py', HERE/'summarize.py', HERE/'run_analysis.py', HERE/'verify.py',
              ROOT/'code/scripts/261018_lianhua_pair/sources.py', AUDIT_PATH]:
        funcs = [f'{n.name}: {n.lineno}–{n.end_lineno}' for n in ast.parse(p.read_text()).body
                 if isinstance(n, ast.FunctionDef) and (p != AUDIT_PATH or n.name == 'fit')]
        code_rows.append({'코드':str(p.relative_to(ROOT)), '함수·행':'; '.join(funcs), 'SHA-256':sha(p)})
    add('reproduction', '5. 코드·재현·검산', [
        f"실제 실행은 {meta['started_at']}–{meta['completed_at']}다. Python {meta['python']}, NumPy {meta['versions']['numpy']}, pandas {meta['versions']['pandas']}, lxml {meta['versions']['lxml']}를 사용했다. 이전 설정·제외·bootstrap·LOO 실행기는 호출하지 않았다. 기존 fit만 재사용한 새 적합 4,000개와 원표 파서 대조를 수행했다.",
        f"저장 결과 {check['split_evaluations']:,}회, 전체 성분쌍 {check['pair_rows']:,}행, 평가 prediction {check['prediction_rows']:,}행을 전수 검산했다. 선정 최솟값, 고정 coefficients의 prediction·분해 항등식·표본 수를 대조했다. 사전에 고른 네 분할·조건의 coefficients를 별도 정규방정식으로 확인했다. 최대 절대 차이는 {check['max_absolute_difference']:.3g}다. 평가 반응 변경이 후보·coefficients를 바꾸지 않는 단위 검사도 통과했다.",
        '기존 결과 폴더를 보존하고 새 결과 폴더가 이미 있으면 분석은 중단한다. 검산은 저장값을 읽으며 네 개의 구현 대조 외에 적합을 반복하지 않는다. 보고서 생성은 저장 CSV·JSON만 읽는다. 아래 명령은 프로젝트 루트에서 기존 NumPy·pandas·lxml 환경으로 실행한다.'
    ], pd.DataFrame(code_rows), '표 3. 계산과 검산 코드의 실제 함수 범위·현재 해시.')
    add('supplement', '6. 전체 후보와 원자료 대응')
    for scenario, label in [('all_40', '40개 batch'), ('remove_S40_same_partitions', '대응 S40 제거')]:
        q = candidates[candidates.scenario == scenario].sort_values(['selected_count','pair_index'], ascending=[False,True])
        frame = pd.DataFrame([{'성분쌍':r.feature_i.replace('_',' ')+' + '+r.feature_j.replace('_',' '),
                  '선정 횟수':int(r.selected_count), '선정 비율':pct(r.selected_count),
                  '선정 때 평가 음수':f'{r.negative_test_count}/{r.selected_count}',
                  '평가 항 중앙값':fmt(r.test_term_median),
                  '평가 비 중앙값':f'{r.test_pair_ratio_median:.4f}'} for r in q.itertuples()])
        add('candidates-'+scenario, '6.'+('1' if scenario == 'all_40' else '2')+'. '+label+'의 모든 21쌍',
            ['후보별 평가 결과는 그 후보가 학습에서 선정된 분할에 한정한다. 서로 다른 후보의 분모와 분할 구성이 다르므로 이 표의 빈도만으로 성분의 우열을 확정하지 않는다.'],
            frame, '후보별 선정과 조건부 평가. 전체 연속값은 candidate_summary.csv에 보존했다.', level=3)
    add('references', '7. 근거 문헌과 저장 자료', [
        'Zhou et al. (2021), Frontiers in Pharmacology 12:648439, DOI 10.3389/fphar.2021.648439. Methods Sample Preparation·Biopotency Assay, Table 3, Supplementary Table S3. 원저자의 품질 지표 선정과 이번 성분쌍 선정은 별도 분석이다.',
        'Varma & Simon (2006), BMC Bioinformatics 7:91, DOI 10.1186/1471-2105-7-91. Methods Nested CV와 Conclusion에서 선정·평가 자료 분리 원칙을 참고했다. 논문은 prediction error의 선택 편향을 검토하며, 본 분석의 covariance 항에 대한 신뢰구간이나 인과적 효과를 정당화하지 않는다.'
    ])
    body, md = [f'<header id="report-start"><h1>{title}</h1><p>2026-11-01 · 제조 batch의 함량·약리 반응</p></header>'], [f'# {title}\n']
    for s in sections:
        tag = 'h'+str(s['level'])
        body.append(f'<{tag} id="{s["id"]}">{escape(s["heading"])}</{tag}>')
        md.append('#'*s['level']+' '+s['heading']+'\n')
        for p in s['paragraphs']:
            body.append('<p>'+escape(p)+'</p>'); md.append(p+'\n')
        if s['frame'] is not None:
            f = s['frame']; columns = [(k,k) for k in f.columns]
            body.append(TOOLS.table(f, columns, escape(s['caption']), 'table-'+s['id']))
            md.extend([s['caption']+'\n', '| '+' | '.join(f.columns)+' |', '| '+' | '.join(['---']*len(f.columns))+' |'])
            md.extend('| '+' | '.join(str(x) for x in row)+' |' for row in f.itertuples(index=False, name=None))
            md.append('')
    formula = '<math display="block" xmlns="http://www.w3.org/1998/Math/MathML"><mrow><msub><mi>T</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub><mo>=</mo><mn>2</mn><msub><mi>β</mi><mi>i</mi></msub><msub><mi>β</mi><mi>j</mi></msub><mi>Cov</mi><mo>(</mo><msub><mi>C</mi><mi>i</mi></msub><mo>,</mo><msub><mi>C</mi><mi>j</mi></msub><mo>)</mo></mrow></math>'
    body.insert(0, '<a class="skip-link" href="#report-start">본문으로</a>')
    text = ''.join(body).replace('<h3 id="evaluation">',formula+'<h3 id="evaluation">')
    links = []
    original = ROOT/'obsidian/99_Assets/research_deliveries/20261006_lianhua_provenance/extracted/Lianhua_Provenance_Evidence_20261006/original'
    paths = [(HERE/'README.md','실행 안내'),(HERE/'define.md','변수 정의'),(HERE/'analysis_plan.json','고정 계획'),
             (original/'DataSheet1.docx','Zhou 공식 보충 S3'),(original/'source.xml','Zhou 전문·Table 3 XML'),
             (ROOT/'obsidian/99_Assets/papers/VarmaSimon2006_Bias_in_error_estimation_cross_validation.pdf','Varma–Simon 출판본 PDF'),
             (ROOT/'obsidian/02_Literature/Zhou2021 연화청온캡슐 40회차 성분-역가.md','Zhou 문헌 노트'),
             (ROOT/'obsidian/02_Literature/VarmaSimon2006 모형 선택과 교차검증 오차의 편향.md','Varma–Simon 전문 정독·PDF')]
    paths += [(p,p.name) for p in sorted(output.iterdir()) if p.suffix in ['.csv','.json']]
    for p,label in paths:
        links.append(TOOLS.local_link(p,target,label))
    text += '<p>'+' · '.join(links)+'</p>'
    commands = ('python3 code/scripts/261101_lianhua_selection/run_analysis.py --output results/runs/2611/lianhua_selection_reproduction\n'
                'python3 code/scripts/261101_lianhua_selection/verify.py --output results/runs/2611/lianhua_selection_reproduction\n'
                'python3 code/scripts/261101_lianhua_selection/report.py --output results/runs/2611/lianhua_selection_reproduction')
    text = text.replace('<h2 id="supplement">','<pre>'+escape(commands)+'</pre><h2 id="supplement">')
    doc = html.fragment_fromstring(text, create_parent='main')
    final = '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>'+TOOLS.STYLE+'</style></head><body>'+NAV.sidebar(doc)+html.tostring(doc,encoding='unicode')+NAV.SCRIPT+'</body></html>'
    assert not re.search(r'[\u3040-\u30ff]', final)
    target.write_text(final)
    md.extend(['## 재현 명령\n','```sh',commands,'```','\n저장 입력·분할·모든 연속값·검산 결과는 같은 폴더의 CSV·JSON과 HTML의 근거 링크를 참조한다.'])
    (output/'report.md').write_text('\n'.join(md))
    (output/'report_record.json').write_text(json.dumps(dict(
        generated_at=datetime.now(ZoneInfo('Asia/Seoul')).isoformat(timespec='seconds'),
        source_sha256=sha(HERE/'report.py'), html_sha256=sha(target),
        reused_helpers=[str(p.relative_to(ROOT)) for p in [Path(TOOLS.__file__),Path(NAV.__file__)]],
        analysis_rerun=False), ensure_ascii=False, indent=2))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEFAULT)
    print(build(parser.parse_args().output.resolve()))
