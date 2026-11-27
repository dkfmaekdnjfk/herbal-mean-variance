"""Build a standalone offline HTML with traceable local evidence links."""
import ast
import json
from html import escape
from pathlib import Path
import re
import pandas as pd
from sources import ROOT, HERE, ORIGINAL, CORE, FEATURES, NAMES, PREVIOUS, sha
from report_tools import STYLE, table, local_link, number, inline_math
from report_methods import methods
from report_results import results
from report_navigation import sidebar, SCRIPT


def appendix(output,target):
    meta=json.loads((output/'analysis_metadata.json').read_text())
    link=lambda path,text:local_link(path,target,text)
    t='''<section id="reproduction"><h2>4. 코드와 재현 근거</h2>
<p>분석은 2026년 10월 18일 실행했다. 2026년 10월 19일 개정에서는 실제 계산 함수와 저장된 결과를 대조하고 방법·그림 해설·재현 경로를 보완했다.
문서 개정 중 분석이나 그림을 다시 계산하지 않았다.
대표 7종 모형과 bootstrap 요약은 기존 값을 재현했고, 같은 coefficients를 유지한 농도 합 관련 분해,
재표집의 공동 부호와 batch 구성, 이중 batch 제외, 함량이 비슷한 관측 batch의 대비, 성분 추가에 따른 LOO 비교를 보강했다.</p>
<p>전체 S3의 함량 280개와 Table 3의 120개 셀(수치 118개·결측 2개)을 이전 자료와 대조했다.
원본 DOCX 대조와 통계 계산의 재현은 다른 확인이다. 대표 모형은 별도 SVD 풀이로 coefficients를 대조했고
coefficients와 함량 covariance로 직접 구한 predicted variance 및 분해 항등식을 확인했다.
기존 bootstrap 요약을 10월 18일의 20,000회 계산과 대조했다. 재표집 상세 CSV는 당시 확인한 보존 폴더에 없어 새로 저장했고,
음수 비율 등 6개 요약값은 상대 허용오차 10⁻⁹·절대 허용오차 10⁻⁸에서 일치했다.
원문–입력 대조의 수치 허용오차는 상대·절대 각각 10⁻¹²였다. 독립 SVD의 coefficients 대조는 상대 10⁻¹⁰·절대 10⁻⁹를 사용했다.</p>
<p>그림은 전부 본문·보충자료의 표와 이번 계산값에서 새로 작성했다. 원논문 그래프의 좌표를 수치로 환산하지 않았다.
내장된 그림·스타일·MathML 수식은 인터넷 없이 열린다. 아래 코드·결과·원문 링크는 프로젝트 안의 상대 경로이며,
HTML 한 파일만 다른 폴더로 옮기면 연결 자료는 함께 옮겨야 한다.</p>'''
    code_rows=[]
    descriptions={
        'sources.py':'전체 보충 DOCX S3와 논문 XML Table 3을 새로 읽어 비교',
        'analysis.py':'고정 coefficients 분해·36조건·820개 제외·780개 관측 대비·960개 LOO',
        'bootstrap.py':'기존 seed·순서의 20,000회 재표집 재현과 공동 부호·표본 구성',
        'run_analysis.py':'실행 경로·출력 보존·독립 SVD 대조',
        'figures.py':'그림 1–4, 모든 패널의 실제 좌표·색·범례',
        'report_methods.py':'개요의 연구질문과 1절 Methods의 자료·분석 방법',
        'report_results.py':'2절 Results와 3절 통합 해석·패널별 설명',
        'report_tools.py':'표·수식·그림의 HTML 표현과 스타일',
        'report_navigation.py':'실제 대절·소절에서 생성하는 고정 목차·좁은 화면 접기·부록 이동',
        'report.py':'전체 결과 부록·참고문헌·상대 링크·본문 조립',
        'test_analysis.py':'scalar covariance·20,000회 저장값·780개 대비·LOO·HTML 링크의 5개 검사',
        '../261006_candidate_verification/model_audit.py':'fit·decomposition: 함량 표준화·regularization·각 성분과 모든 성분쌍의 variance 항'}
    for name,description in descriptions.items():
        p=HERE/name
        functions=[f'{n.name}: {n.lineno}–{n.end_lineno}' for n in ast.parse(p.read_text()).body
                   if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and
                   (name!='../261006_candidate_verification/model_audit.py' or n.name in ['fit','decomposition'])]
        code_rows.append(dict(file=name,lines='; '.join(functions),role=description,
                              sha256=sha(p)))
    t+='<h3 id="code-map">4.1. 본문과 코드의 대응</h3>'
    t+=table(pd.DataFrame(code_rows),[('file','코드'),('lines','함수·클래스와 행 번호'),('role','본문·계산 대응'),('sha256','현재 SHA-256')],
        '표 7. 실제 계산·그림·문서 생성 함수의 대응. 행 번호와 SHA-256은 이번 개정에 사용한 소스 기준이다. 10월 18일 계산에 사용한 소스 해시는 analysis_metadata.json에 별도로 보존한다.','table7')
    t+='<p>공통 ridge 계산은 '+link(HERE.parent/'261006_candidate_verification/model_audit.py',
        'model_audit.py의 fit·decomposition')+'을 import한다. 실제 함수 범위는 표 7에 제시한다. 표준화·확장 최소제곱·variance 항을 새로 복제하지 않았다.</p>'
    t+='<p>'+link(HERE/'README.md','실행 안내')+' · '+link(HERE/'define.md','함수·변수 정의')+' · '+link(HERE/'analysis_plan.json','이번 질문과 선택 기준')+'</p>'
    t+='<h3 id="inputs">4.2. 입력과 산출물</h3><p>계산 입력은 '+link(ORIGINAL/'DataSheet1.docx','원논문 보충 S3')+'와 '+link(ORIGINAL/'source.xml','원논문 Table 3을 포함한 XML')+'이다. sources.load_source가 batch 번호로 대응시켜 published_measurements.csv에 저장한다. 함량 280개·반응 관련 120개 셀은 이전 lq_40_analysis_rows.csv와 대조한다. analysis.main_analysis는 이 40행의 7종 함량과 PT를 받아 coefficients·분해·제외·관측 대비·LOO 파일을 생성하고, bootstrap.run_bootstrap은 같은 행을 재표집해 상세 CSV와 행 인덱스를 저장한다. figures.py는 저장 CSV만 읽어 그림을 만들고, report.py는 같은 CSV·그림을 읽어 본문과 부록을 조립한다.</p>'
    t+='''<h3 id="reproduction-commands">4.3. 재현 명령과 실행 환경</h3>
<p>프로젝트 루트에서 실행한다. 아래 python3는 NumPy·pandas·lxml을 사용할 수 있는 Python을 뜻하며,
그림 단계에는 matplotlib도 필요하다. 원 분석에서는 묶음 Python(계산·HTML)과 Homebrew Python(그림)을 구분해서 사용했다.</p>
<pre># 1. 원자료 읽기와 모든 분석: 아직 존재하지 않는 프로젝트 내부 폴더 지정
python3 code/scripts/261018_lianhua_pair/run_analysis.py --output results/runs/2610/lianhua_reproduction
# 2. 저장된 결과에서 그림 생성
python3 code/scripts/261018_lianhua_pair/figures.py --output results/runs/2610/lianhua_reproduction
# 3. 저장된 결과와 그림에서 HTML 생성
python3 code/scripts/261018_lianhua_pair/run_analysis.py --report-only --output results/runs/2610/lianhua_reproduction</pre>
<p>예시 경로가 이미 있으면 다른 이름을 지정한다. 계산 단계는 출력 폴더가 있으면 중단하므로 원래 결과를 지울 필요가 없다.
위 명령의 HTML은 지정한 폴더의 report.html이며, 원래 보고서를 덮어쓰지 않는다.
현재 구현은 HTML의 상대 경로 기록에 프로젝트 루트를 사용하므로 결과 폴더도 프로젝트 내부로 지정한다.
기본 결과 폴더에 --report-only를 실행하면 본 보고서와 report_sources.json을 갱신하므로, 원본을 보존하는 재현에는 위의 별도 경로를 사용한다.</p>'''
    t+=f'<p>원 분석 환경: Python {meta["version"]}, NumPy {meta["numpy_version"]}, pandas {meta["pandas_version"]}. 소스 해시·원본 경로·실행 환경은 '+link(output/'analysis_metadata.json','analysis_metadata.json')+'과 '+link(output/'source_record.json','source_record.json')+'에서 확인할 수 있다. 문장 개정은 report_methods.py·report_results.py·report.py에 반영하여 HTML 재생성 때도 유지되게 했다.</p>'
    t+='''<h3 id="verification">4.4. 확인한 범위</h3>
<p>10월 18일에는 원문 표 대조·분석 실행·5개 테스트와 Safari 화면 확인을 수행했다.
이번 개정은 코드·원문·저장 수치와 문장을 대조하는 작업으로, 20,000회 재표집이나 960개 LOO를 다시 실행한 기록이 아니다.
문서 개정의 파일 대조와 화면 확인은 분석 재실행과 구별한다. 본문의 수치와 그림은 저장 결과를 유지한다.</p></section>
<section id="supplement"><h2>보조 자료</h2>
<details id="full-tables"><summary>전체 측정값·coefficients·성분쌍·민감도 표</summary>'''
    tables=[
        ('published_measurements.csv','원논문·보충자료의 40개 batch 측정값. 성분 mg/g, PT U/µg, R·FL은 원문 표기'),
        ('coefficients.csv','대표 모형 coefficients, 성분 평균·표본 SD(mg/g), 7종 합에 대한 기울기'),
        ('all_21_pair_terms.csv','7종 성분의 모든 21개 성분쌍. covariance (mg/g)², pair term (U/µg)²'),
        ('sensitivity_models.csv','36개 반응 처리·S40 포함·regularization 조건. pair term과 variance는 (U/µg)²'),
        ('cross_validation_summary.csv','24개 성분 집합·regularization 조건. RMSE U/µg, Q² 무단위'),
        ('observed_batch_contrast_summary.csv','모든 거리 조건의 관측 비교 요약. potency 차이 U/µg')]
    for ix,(filename,label) in enumerate(tables,1):
        d=pd.read_csv(output/filename)
        if filename=='published_measurements.csv':
            d['relative_potency_R_as_printed']=d.relative_potency_R_as_printed.map(lambda value:number(value,3))
        if filename=='coefficients.csv':d['feature']=NAMES
        columns=[(c,c.replace('_',' ')) for c in d.columns]
        t+=table(d,columns,f'부록 표 A{ix}. {label}. 출처: '+link(output/filename,filename),f'appendix_table{ix}')
    t+='</details><details id="all-files"><summary>모든 상세 계산 파일과 코드</summary><ul>'
    for p in sorted(output.iterdir()):
        if p.is_file() and p.suffix in ['.csv','.json','.npz']:
            t+='<li>'+link(p,p.name)+'</li>'
    for p in sorted(HERE.glob('*.py')):
        t+='<li>'+link(p,'코드: '+p.name)+'</li>'
    t+='''</ul><p>bootstrap_draw_indices.npz의 각 행은 한 번의 재표집이며, 값은 published_measurements.csv의 0부터 시작하는 행 번호다.
without_S40 배열에서는 S40을 제외한 행 번호를 사용한다. bootstrap CSV의 draw 번호와 대응한다.
all_780_observed_batch_contrasts.csv에는 조건을 충족하지 않은 비교까지 모두 포함했다.</p></details></section>
<section id="references"><h2>참고문헌과 원문</h2>
<p>Zhou Y, Niu M, Zhang D, Liu Z, Wu Q, Chen J, Zhang H, Zhang P, Pei J. (2021).
<em>Screening for Anti-Inflammation Quality Markers of Lianhua Qingwen Capsule Based on Network Pharmacology, UPLC, and Biological Activity.</em>
Frontiers in Pharmacology. DOI: <a href="https://doi.org/10.3389/fphar.2021.648439">10.3389/fphar.2021.648439</a>.</p>
<p>직접 사용한 위치는 다음과 같다. 논문의 Preparation of Sample Solutions는 정량용 메탄올 추출 조건,
Determination of Biological Potency 아래의 동명 소절은 효소시험용 DMSO 추출 조건을 설명한다.
Biopotency Assay와 원논문 Table 2는 S40·celecoxib의 비교와 기준 potency의 정의,
원논문 Table 3은 이번 반응 자료, 전체 DataSheet1.docx의 Supplementary Table S3는 함량 자료의 출처다.
성분의 본초 유래는 Discussion에서, 정제 성분 검증 범위는 Experimental Validation·원논문 Figure 6에서 확인했다.
본 보고서의 그림 1–4와 달리 원논문 Figure 6은 수치 계산에 사용하지 않았다. 보존 원문은 아래 링크에서 확인할 수 있다.</p>'''
    t+='<p>'+link(ORIGINAL/'source.xml','보존된 전체 논문 XML')+' · '+link(ORIGINAL/'DataSheet1.docx','전체 보충 DataSheet1.docx')+' · '+link(ROOT/'obsidian/99_Assets/papers/Zhou2021_LianhuaQingwen.html','보존된 출판사 본문 HTML')+'</p>'
    t+='<p>앞선 결과: '+link(ROOT/'obsidian/06_Plans/REPORT 261013 다성분 처방의 성분 공변동과 반응 변동 통합 중간보고서.html','통합 중간보고서 6절·7절')+' · '+link(PREVIOUS/'lq_model_summary.csv','기존 60조건 요약')+' · '+link(CORE/'Lianhua_bootstrap_independent_checks.json','기존 bootstrap 요약')+'</p>'
    t+='</section>'
    return t, code_rows


def build_report(output,target):
    meta=json.loads((output/'analysis_metadata.json').read_text())
    before='<header id="report-start"><h1>연화청온캡슐 성분쌍의 조성 변동과 반응 상쇄</h1>'
    before+='''<p>forsythoside A–isochlorogenic acid B · COX-2 억제 potency</p>
<p class="small">작성일·자료 확인일: 2026년 10월 18일 · 개정일: 2026년 10월 19일 · Zhou 등(2021)의 40개 batch를 이용한 심층 분석</p></header>
<section id="overview"><h2>주요 결과</h2>
<p><mark>forsythoside A와 isochlorogenic acid B의 함량은 batch 사이에서 음의 covariance를 보였고,
추정한 반응 관계를 적용하면 두 성분에 따른 potency prediction 변화가 서로 보완되었다.</mark>
그 보완 관계는 7종 성분의 mg/g 합과 선형적으로 연결된 변동과 나머지 조성 변동을 나누어 설명할 수 있었다.
후보 항 −2,688.09 (U/µg)²는 7종 성분의 mg/g 합과 연결된 항 +1,208.46과 나머지 조성 차이의 항 −3,896.55의 합이었다.</p>
<p>후보 항은 한 batch·두 batch 제외에서 모두 음수였지만, batch 행 재표집에서는 86.36%가 음수였다.
방향이 달라진 경우의 89.22%는 coefficients 곱이 양수인 채 함량 covariance가 양수로 바뀐 경우였다.</p>
<p>두 후보 성분을 더하면 다른 5종만 사용하는 모형보다 제외 batch의 potency 오차제곱합이 16.38% 작았다.
그러나 다른 성분이 비슷한 8개 비교에서도 두 성분의 prediction 변화가 보완되는 정도와 실제 potency 차이는 일치하지 않았다.
조성 차이에 따른 상쇄 후보를 구체화한 결과와, 실제 반응 안정화에 남은 설명을 함께 제시한다.</p></section>'''
    tail,code=appendix(output,target)
    body=before+methods(output,target)+results(output)+tail
    # Link references in text, not headings/captions/IDs; panel suffix remains after the figure number.
    from lxml import html as LH
    tree=LH.fromstring('<div>'+body+'</div>')
    tree.insert(1,tree.xpath('./section[@id="question"]')[0])
    for node in tree.xpath('.//p'):
        markup=LH.tostring(node,encoding='unicode')
        # Only plain text portions are linked so existing anchors cannot be nested.
        parts=re.split(r'(<a\b[^>]*>.*?</a>|<[^>]+>)',markup,flags=re.S)
        for ix,part in enumerate(parts):
            if not part.startswith('<'):
                part=re.sub(r'그림 ([1-4])',lambda m:f'<a href="#fig{m[1]}">그림 {m[1]}</a>',part)
                part=re.sub(r'(?<!부록 )표 ([1-7])(?!\d)',lambda m:f'<a href="#table{m[1]}">표 {m[1]}</a>',part)
                part=re.sub(r'식 \(([1-4])\)',lambda m:f'<a href="#eq{m[1]}">식 ({m[1]})</a>',part)
                part=re.sub(r'부록 표 A([1-6])',lambda m:f'<a href="#appendix_table{m[1]}">부록 표 A{m[1]}</a>',part)
                parts[ix]=part
        replacement=LH.fromstring(''.join(parts))
        node.getparent().replace(node,replacement)
    body=''.join(LH.tostring(child,encoding='unicode') for child in tree)
    navigation=sidebar(tree)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>연화청온캡슐 성분쌍의 조성 변동과 반응 상쇄</title><style>'+STYLE+'</style></head><body>'
        '<a class="skip-link" href="#main">본문으로 이동</a>'+navigation+'<main id="main" tabindex="-1">'+body+'</main>'+SCRIPT+'</body></html>')
    (output/'report_sources.json').write_text(json.dumps(dict(report=str(target.relative_to(ROOT)),
        html_sha256=sha(target),code=code,analysis_python=meta['python'],analysis_executed=True,
        analysis_execution_date=meta['date'],report_revision_date='2026-10-19',
        analysis_reexecuted_for_revision=False,figures_regenerated_for_revision=False,
        figures_embedded=4,mathml_equations=4),ensure_ascii=False,indent=2))
