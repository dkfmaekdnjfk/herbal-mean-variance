"""Self-contained purpose, source structure and methods of the follow-up."""
import pandas as pd
from sources import FEATURES, NAMES, HERE, ROOT, ORIGINAL
from report_tools import table, equation, local_link, inline_math


def methods(output,target):
    data=pd.read_csv(output/'published_measurements.csv')
    source_table=pd.DataFrame([
        dict(item='성분 함량',source='전체 DataSheet1.docx, Supplementary Table S3',unit='분말 1g당 성분량(mg/g)',detail='S01–S40의 40개 batch × 7종 성분 = 280개 값'),
        dict(item='COX-2 억제 potency',source='원논문 Table 3',unit='원문 표기 U/µg',detail='S40=1,000. 값이 클수록 기준시료 대비 억제 potency가 큼'),
        dict(item='반응 불일치 확인',source='원논문 Table 3의 S05·S27',unit='R: 상대값, PT: U/µg',detail='S05 R=.645, PT=510; S27 R=.510, PT=645. 원문 값을 유지'),
        dict(item='개별 성분의 작용',source='원논문 Experimental Validation 및 Figure 6',unit='농도별 COX-2 억제율',detail='isochlorogenic acid B 등 3종을 시험. forsythoside A는 해당 검증에 포함되지 않았고 Figure 6을 수치로 판독하지 않음')])
    text='''<section id="question"><h2>개요와 연구질문</h2>
<p>서로 다른 본초에서 유래한 성분의 함량이 조건 X에 따라 달라질 때, 각 성분에 따른 약리 반응 변화가 서로 보완되어 같은 반응의 batch 간 차이를 줄일 수 있는지 평가한다.
본 자료에서는 같은 제조사의 batch마다 함량과 반응이 얼마나 다른지를 관찰한다. 원료·추출·생산 조건은 차이를 만들 수 있는 X의 예이지만,
원인별 측정값은 제공되지 않았다. S01–S40은 시간 순서나 원인의 크기가 아니라 batch를 구별하는 번호다.</p>
<p>앞선 보고는 forsythoside A–isochlorogenic acid B의 음의 함량 covariance와 같은 방향의 regression coefficients가 음의 성분쌍 항을 만든다는 사실을 제시했다.
이번에는 후보를 새로 찾기보다, 음의 항이 어떤 조성 변화와 표본 구성에서 형성되고 실제 COX-2 potency 차이와 얼마나 대응하는지 조사했다.
여러 성분이 함께 바뀐 결과를 두 성분의 보완 관계로만 설명하는 경우와, 다른 성분이 비슷한 상황에서도 후보 관계를 관찰할 수 있는 경우를 구별하기 위해서다.</p>
<p>연구질문은 함량으로 potency를 잘 predict하는 데서 끝나지 않는다. 당초 response variance 수식의 성분별 감도에 대응할 관찰 자료의 대리값을 추정하고,
그 값과 함량 covariance를 연결해 상쇄 후보를 구체화한다. regression coefficient는 다른 정량성분을 함께 고려한 조건부 관계다.
성분 하나만 독립적으로 바꿨을 때의 실제 반응 기울기와 구별하며, 이번 자료에서 추정하는 관계는 <a href="#model">1.2절</a>에서 정의한다.</p>
<p>후보 선택과 기존 결과를 알고 시작한 후속 탐색이다. 함량표에서 비교 가능한 batch 수를 확인한 뒤 근접 기준을 정했으며, 관측 반응이 비슷한 batch를 골라 분석한 것은 아니다.</p></section>
<section id="methods"><h2>1. Methods</h2>
<section id="data"><h3>1.1. 제제·원자료·측정 단위</h3>
<p>Zhou 등(2021)은 연교·금은화 등 13종의 원료로 구성되는 연화청온캡슐의 항염 품질지표를 조사하였다.
제조사 YILING에서 확보한 40개 batch의 7종 성분을 액체 크로마토그래피로 정량하고, 같은 batch의 사이클로옥시게나아제-2(cyclooxygenase-2, COX-2) 효소 억제 potency를 평가했다.
batch는 논문에서 구분한 생산 단위이며 이번 분석에서 batch 하나가 함량 7개와 potency 하나를 갖는 관측 단위다.</p>
<p>성분 정량은 제제 분말 0.35 g을 60% 메탄올 20 mL로 40분 초음파 추출한 용액, 효소시험은 분말 0.35 g을 디메틸설폭사이드 10 mL로 30분 추출한 별도 용액을 사용했다.
따라서 함량과 반응은 같은 batch로 대응하지만, mg/g 값이 효소시험액 안에서 실제 측정한 성분 농도는 아니다.
7종 성분은 chlorogenic acid, rutin, forsythoside A, phillyrin, isochlorogenic acid C, isochlorogenic acid B, caffeic acid다.</p>
<p>원문 고찰은 forsythoside A를 연교(Forsythia suspensa), isochlorogenic acid B를 금은화(Lonicera japonica)와 연결한다.
각 성분이 실제 제제에서 오직 해당 본초에서만 공급된다는 정량 자료는 제공되지 않았다.
원문의 정제 성분 COX-2 검증은 chlorogenic acid와 isochlorogenic acid B·C를 대상으로 하며, forsythoside A는 포함하지 않았다.</p>'''
    text+=table(source_table,[('item','측정 대상'),('source','출처와 위치'),('unit','단위'),('detail','분석 대응')],
                '표 1. 실제 분석에 사용한 자료와 성분 작용 검증의 범위. 함량·potency의 분석 단위는 각각 동일한 40개 batch다.','table1')
    text+='''<p>원논문의 효소시험은 효소 활성 대조군과 시료군의 형광을 비교하여 COX-2 억제율을 구한다.
원논문 Table 2는 기준시료 S40의 15·30·60·120 µg/mL와 표준물질 celecoxib의 네 단계 농도에서 억제율을 제시한다.
Biopotency Assay에서는 세 번의 반복 측정과 S40=1,000 U/µg라는 기준을 설명한다.
원논문 Table 3의 PT는 기준시료에 대한 각 batch의 potency이며, 한 농도에서 측정한 억제율(%) 그 자체가 아니다.
값이 크면 S40 대비 COX-2 억제 potency가 크다는 뜻이다. R은 S40 대비 상대 potency로, 원칙적으로 R에 1,000을 곱하면 PT에 대응한다.
이번 분석은 저자가 제시한 batch별 PT 하나를 사용한다. 세 번의 시험 반복을 별도 관측값 120개로 늘리지 않았다.
FL%는 원문의 신뢰한계 관련 값이지만 분모와 계산식을 충분히 확인할 수 없어 표준편차나 standard error로 변환하지 않았다.
S40의 R·FL% 빈칸은 원자료에서 유지한다. 분석에 필요한 7종 성분과 PT에는 결측이 없고 batch 번호의 중복도 없다.
논문 표에 제시된 반올림 값을 그대로 사용했으며, 결측 성분값을 채우거나 함량 단위를 바꾸지 않았다.
각 batch는 같은 가중치로 적합했고 FL%를 이용한 가중 적합은 하지 않았다.</p>
<p>U는 논문이 기준시료를 통해 정한 potency 단위이며, 원논문 Table 3의 U/µg 표기를 그대로 사용한다.
개별 형광값에서 PT를 산출한 전체 계산식과 반복별 반응값은 분석 자료에 없으므로 PT를 다시 산출하거나 오차막대를 만들지 않았다.
공통 기준 S40의 측정오차로 batch별 potency 추정이 연동될 수 있다. S40 행을 제외하는 계산과 기준시료의 공통 오차를 제거하는 일은 다르다.</p>
<p>이번에 보존된 전체 보충 DOCX의 S3를 새로 읽어 함량 280개를 기존 분석 자료와 대조했다. 본문 Table 3도 보존 논문 XML에서 새로 읽어 40개 batch의 3개 열을 대조했다.
함량·반응 값과 결측 위치가 기존 자료와 일치했다. 원본 DOCX 해시는 기존 확인 기록과 같은 c9a124…e24b6이다. 기기 신호나 개별 시험 well 값을 검증한 기록과는 구별한다.</p></section>
<h3 id="model">1.2. 성분별 반응 관계를 추정하는 모형</h3>
<p>함량 변화와 potency 변화의 관계를 추정하여 성분쌍의 변동이 상쇄 방향인지 평가한다. 7종 성분을 함께 사용한 기존 ridge regression을 유지했다.
각 성분의 함량에서 분석 batch의 평균을 빼고 표본 표준편차로 나누어 표준화한다. 반응은 평균만 빼며 U/µg 단위를 유지한다.
7종 성분을 모두 함께 사용하며, 변수 선택으로 성분을 제거하지 않았다.</p>'''
    text+='<p>표준화한 함량은 '+inline_math('<mfrac><mrow><msub><mi>c</mi><mi>bi</mi></msub><mo>−</mo><msub><mover><mi>c</mi><mo>¯</mo></mover><mi>i</mi></msub></mrow><msub><mi>s</mi><mi>i</mi></msub></mfrac>')+'다. 여기서 '+inline_math('<msub><mi>s</mi><mi>i</mi></msub>')+'는 해당 성분의 표본 표준편차(mg/g)이며, 평균에서 벗어난 차이의 제곱합을 batch 수보다 1 작은 값으로 나눈 뒤 제곱근을 취해 구한다. 표준화한 값이 1이면 평균보다 표준편차 1배만큼 함량이 높다는 뜻이다. 반응 관계를 원래 함량 단위로 표현하면 다음과 같다.</p>'
    text+=equation('<msub><mover><mi>y</mi><mo>^</mo></mover><mi>b</mi></msub><mo>=</mo><mover><mi>y</mi><mo>¯</mo></mover><mo>+</mo>'
        '<munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mn>7</mn></munderover>'
        '<msub><mi>β</mi><mi>i</mi></msub><mo>(</mo><msub><mi>c</mi><mi>bi</mi></msub><mo>−</mo><msub><mover><mi>c</mi><mo>¯</mo></mover><mi>i</mi></msub><mo>)</mo>', 'eq1',1)
    text+='<p>식 (1)에서 '+inline_math('<mi>b</mi>')+'는 batch 번호, '+inline_math('<mi>i</mi>')+'는 위에 나열한 7종 성분의 번호다. '+inline_math('<msub><mi>c</mi><mi>bi</mi></msub>')+'는 해당 batch에서 측정한 성분 함량(mg/g), '+inline_math('<msub><mover><mi>c</mi><mo>¯</mo></mover><mi>i</mi></msub>')+'는 성분별 표본평균이다. '+inline_math('<msub><mi>y</mi><mi>b</mi></msub>')+'는 측정한 COX-2 potency, '+inline_math('<mover><mi>y</mi><mo>¯</mo></mover>')+'는 평균 potency, '+inline_math('<msub><mover><mi>y</mi><mo>^</mo></mover><mi>b</mi></msub>')+'는 함량으로 구한 prediction이며 단위는 U/µg다. '+inline_math('<msub><mi>β</mi><mi>i</mi></msub>')+'는 원래 mg/g 단위로 환산한 regression coefficient다. 다른 정량성분의 값을 같게 놓았을 때 해당 성분 함량이 1 mg/g 다른 두 조성의 prediction 차이를 나타내며, 단위는 (U/µg)/(mg/g)다. 평균만 사용하는 모형은 각 batch에 같은 평균 potency를 부여하지만, 식 (1)은 성분 함량의 차이에 따라 반응 차이를 배분한다.</p>'
    text+='''<p>표준화한 성분을 사용해 관측 potency와 prediction 차이의 제곱합에 표준화 coefficients 제곱합의 λ배를 더한 목적함수를 최소화했다.
λ는 regularization parameter이며, 값이 클수록 표준화 coefficients의 크기를 작게 정하는 제약이 강해진다.
함량이 서로 연관된 성분들에 반응을 배분하는 결과가 이 선택에 얼마나 의존하는지 확인하려는 비교다.
대표값은 기존 분석과 같은 1이며, 목적함수는 표본 수로 나눈 평균이 아니라 제곱합을 사용한다. 절편에 해당하는 평균에는 regularization을 적용하지 않았다.
λ=0은 regularization이 없는 최소제곱이고, 0.01·0.1·1·10·100도 모두 제시했다. 결과가 가장 좋은 값을 선택하지 않았다.
표준화 함량에 대한 coefficient를 해당 성분의 표본 표준편차로 나눠 식 (1)의 원래 단위 coefficient로 환산했다.
계산은 표준화 함량에 regularization 항에 해당하는 행을 추가한 최소제곱 풀이를 사용했다. 상세 구현과 함수 위치는 <a href="#table7">표 7</a>에 제시한다.</p>
<p>원논문의 PT 유지, 상대 potency R에 1,000을 곱한 값 사용, 불일치가 있는 batch S05·S27 제외의 3가지 처리를 비교했다.
S05·S27을 제외하는 조건에서도 나머지 반응은 PT를 유지했다. 이 비교는 논문의 두 열 중 어떤 값을 사용하는지가 결론에 영향을 주는지 확인한다.
S40 포함·제외와 6개 regularization parameter를 조합하여 모두 36개 조건을 계산했다.
PT와 R×1,000 조건은 S40 포함 시 40개·제외 시 39개 batch이고, S05·S27 제외 조건은 각각 38개·37개 batch다.
각 적합에 쓰는 자료에서 함량 평균·표준편차·반응 평균을 다시 구했다.
R×1,000 조건의 S40은 논문 정의대로 1,000이다. 각 조건은 서로 다른 생물학적 실험이 아니라 같은 자료의 처리에 대한 민감도 분석이다.</p>
<h3 id="pair-variance">1.3. 두 성분의 변화가 서로 보완되는지 계산</h3>
<p>A는 forsythoside A, B는 isochlorogenic acid B를 뜻한다. 두 성분의 평균 대비 함량 차이에 각각 β를 곱한 값이 해당 성분에 따른 potency prediction 변화다.
두 변화의 합의 variance는 다음과 같다.</p>'''
    text+=equation('<mi mathvariant="normal">Var</mi><mo>(</mo><msub><mi>β</mi><mi>A</mi></msub><msub><mi>c</mi><mi>A</mi></msub><mo>+</mo><msub><mi>β</mi><mi>B</mi></msub><msub><mi>c</mi><mi>B</mi></msub><mo>)</mo><mo>=</mo>'
      '<msubsup><mi>β</mi><mi>A</mi><mn>2</mn></msubsup><mi mathvariant="normal">Var</mi><mo>(</mo><msub><mi>c</mi><mi>A</mi></msub><mo>)</mo><mo>+</mo>'
      '<msubsup><mi>β</mi><mi>B</mi><mn>2</mn></msubsup><mi mathvariant="normal">Var</mi><mo>(</mo><msub><mi>c</mi><mi>B</mi></msub><mo>)</mo><mo>+</mo>'
      '<mn>2</mn><msub><mi>β</mi><mi>A</mi></msub><msub><mi>β</mi><mi>B</mi></msub><mi mathvariant="normal">Cov</mi><mo>(</mo><msub><mi>c</mi><mi>A</mi></msub><mo>,</mo><msub><mi>c</mi><mi>B</mi></msub><mo>)</mo>', 'eq2',2)
    text+='<p>Var은 sample variance, Cov는 sample covariance이며 분모는 '+inline_math('<mi>n</mi><mo>−</mo><mn>1</mn>')+'이다. '+inline_math('<mi>n</mi>')+'은 해당 계산에 사용한 batch 수로 대표 모형에서는 40이다. 2는 제곱 전개에서 A×B와 B×A가 각각 한 번씩 나타나기 때문에 붙는다. 마지막 항이 음수이면 같은 coefficients와 각 성분의 variance를 유지했을 때, covariance 항을 제외한 합보다 두 성분의 합의 variance가 작다. 단위는 (U/µg)²다. 평균을 빼더라도 variance는 바뀌지 않으므로 식 (2)는 식 (1)의 평균 대비 함량에도 그대로 적용된다. 7종 성분에서 서로 다른 쌍은 7×6/2=21개다. 각 쌍을 한 번씩만 더하며, 2를 다시 곱하지 않는다. 각 성분의 coefficient 제곱에 함량 variance를 곱해 더한 값에 21개 성분쌍 항을 더하면 7종 모형의 predicted variance가 된다. 전체 결과는 부록 표 A3에 제시한다.</p>'
    text+='''<h3 id="composition-method">1.4. 7종 성분의 mg/g 합과 나머지 조성 차이</h3>
<p>시료 1g당 정량한 7종 성분의 합이 큰 batch와 작은 batch에서는 여러 성분이 함께 높거나 낮을 수 있다.
두 후보 성분의 반대 방향 관계가 그런 차이와 연결되는지, 같은 합 수준에서 남는 조성 차이와 연결되는지 알아보기 위해 변동을 나눴다.
여기서 합은 제제 전체 성분의 총량이나 1회 투여량이 아니라, 측정한 7종 성분의 mg/g 값을 더한 수치다.</p>'''
    text+=equation('<msub><mi>c</mi><mi>bi</mi></msub><mo>−</mo><msub><mover><mi>c</mi><mo>¯</mo></mover><mi>i</mi></msub><mo>=</mo>'
      '<msub><mi>a</mi><mi>i</mi></msub><mo>(</mo><msub><mi>T</mi><mi>b</mi></msub><mo>−</mo><mover><mi>T</mi><mo>¯</mo></mover><mo>)</mo><mo>+</mo><msub><mi>r</mi><mi>bi</mi></msub><mo>,</mo>'
      '<mspace width="1em"/><msub><mi>a</mi><mi>i</mi></msub><mo>=</mo><mfrac><mrow><mi mathvariant="normal">Cov</mi><mo>(</mo><msub><mi>c</mi><mi>i</mi></msub><mo>,</mo><mi>T</mi><mo>)</mo></mrow><mrow><mi mathvariant="normal">Var</mi><mo>(</mo><mi>T</mi><mo>)</mo></mrow></mfrac>','eq3',3)
    text+='<p>T는 각 batch의 7종 성분 mg/g 합이며, 평균 T는 40개 batch의 표본평균이다. a는 성분 함량과 합의 선형 관계를 나타내는 기울기다. r은 평균 대비 함량 차이에서 합과 선형적으로 연결된 부분을 뺀 값이다. 예를 들어 합이 높은 batch라서 함께 높은 부분과, 합으로 설명되지 않는 성분별 조성 차이를 나눈다. 원래 β는 다시 추정하지 않고 그대로 유지한다.</p>'
    text+=equation('<mi mathvariant="normal">Cov</mi><mo>(</mo><msub><mi>c</mi><mi>A</mi></msub><mo>,</mo><msub><mi>c</mi><mi>B</mi></msub><mo>)</mo><mo>=</mo>'
      '<msub><mi>a</mi><mi>A</mi></msub><msub><mi>a</mi><mi>B</mi></msub><mi mathvariant="normal">Var</mi><mo>(</mo><mi>T</mi><mo>)</mo><mo>+</mo><mi mathvariant="normal">Cov</mi><mo>(</mo><msub><mi>r</mi><mi>A</mi></msub><mo>,</mo><msub><mi>r</mi><mi>B</mi></msub><mo>)</mo>', 'eq4',4)
    text+='''<p>합과 r의 sample covariance가 0이므로 서로 교차하는 항이 사라져 위 등식이 성립한다.
각 항에 같은 2β<sub>A</sub>β<sub>B</sub>를 곱하면 후보 항도 두 부분으로 정확히 나뉜다.
물리적으로 독립적인 두 원인을 분리한 것이 아니라, 관찰한 조성 차이를 합과 연결된 부분과 나머지로 구분한 결과다.
합에는 후보 성분 자체가 들어 있으므로 추출 수율이나 공통 희석의 인과적 영향이라고 특정하지 않는다.
또한 합과의 관계를 뺀 7종 성분의 r은 서로 더하면 0이 된다. 따라서 합을 일정하게 고려하는 처리 자체도 성분 사이에 음의 관계를 만들 수 있다.
나머지 조성에서 음의 항이 더 크다는 결과는 기존 함량 관계를 나눈 설명이지, 독립적으로 상쇄를 재확인한 실험 근거가 아니다.</p>
<p>앞선 총농도 고려 모형은 합과 관련된 변동을 뺀 뒤 coefficients도 새로 추정했다. 합을 뺀 7종 성분은 합이 0이 되는 선형 관계가 생겨 rank가 6이다.
그 조건에서 ridge가 선택한 개별 coefficients의 항과, 이번에 원래 coefficients를 유지한 분해는 다른 계산이다.
이번 비교는 같은 성분별 반응 관계를 유지하면서 어느 조성 변동이 음의 항을 만드는지 구별하는 데 목적이 있다.</p>
<h3 id="resampling-method">1.5. 표본 구성에 대한 불확실성</h3>
<p>한 batch 제외 40개와 두 batch 제외 780개 조건에서 표준화·ridge·covariance를 모두 다시 계산했다.
관측한 batch 구성이 달라질 때 후보의 함량 관계와 반응 관계가 얼마나 달라지는지 보기 위해 bootstrap을 사용했다.
S40 포함 40개 행에서 40개를, S40 제외 39개 행에서 39개를 복원 추출했다.
NumPy default_rng에 seed 20261002를 한 번 지정하고 S40 포함 후 제외 순서로 각각 10,000회를 계산했다.
두 조건 사이에서 난수 생성을 다시 시작하지 않았다. 기존 6개 요약 통계량과의 대조는 <a href="#reproduction">4절</a>에 구분한다.</p>
<p>각 재표집에서 함량 7개와 potency를 한 batch 행으로 함께 복원 추출하며 같은 batch가 여러 번 등장할 수 있다.
새 batch나 시험 반복을 생성하는 것이 아니라 관측된 batch들의 비중이 달라질 때 결과가 얼마나 달라지는지 평가한다.
각 재표집에서 평균·표준편차·λ=1인 7종 모형을 다시 적합하고 covariance와 두 coefficients의 곱의 공동 부호, 성분쌍 항, 각 batch의 출현 횟수를 저장했다.
음의 항이 아닌 재표집과 음의 항인 재표집에서 batch의 평균 출현 횟수를 비교하되 이를 batch의 인과적 영향으로 해석하지 않는다.
중앙 95% 참고범위는 재표집 값의 2.5·97.5백분위수다. pandas quantile의 기본 선형 보간을 사용했다.
이 범위와 음수 비율은 관측 자료를 재표집했을 때의 변동을 기술하며, 실제 실험에서 상쇄가 일어날 확률을 추정하는 값은 아니다.</p>
<h3 id="contrast-method">1.6. 다른 성분이 비슷한 batch에서 실제 반응 비교</h3>
<p>40개 batch의 모든 780개 비교를 보존했다. 후보 이외 5종 성분 각각의 batch 간 차이를 40개 batch의 표본 표준편차로 나누고,
차이 제곱의 평균에 제곱근을 취한 root mean square(RMS) 거리를 계산했다. 5종 성분이 같은 batch는 없으므로 거리가 작을수록 다른 성분 차이가 작은 비교라는 뜻이다.</p>
<p>RMS≤0.5를 주 비교로 삼고 0.25·0.75·1.0도 제시했다. 후보 성분의 변화가 미미한 비교를 구별하기 위해 두 후보 성분이 반대 방향으로 다르고
각 성분 차이의 절대값이 0.5 표준편차 이상인 비교를 따로 제시했다. 함량 분포를 확인한 뒤 정한 탐색 조건이며 biological equivalence의 허용폭은 아니다.
RMS≤0.5는 각 성분의 차이가 모두 0.5 이하라는 조건과도 다르다.</p>
<p>각 batch 비교에서 β<sub>A</sub>×함량 차이와 β<sub>B</sub>×함량 차이를 각각 구하고 합을 계산했다.
상쇄 정도는 1−|두 변화의 합|/(각 변화 절대값의 합)으로 표현하며, 0은 같은 방향의 합, 1은 두 prediction 변화의 합이 0임을 뜻한다.
이는 모형에서의 보완 정도이며 observed response variance 감소율이 아니다.
실제 potency 차이와 나머지 5종까지 포함한 prediction 차이도 함께 비교했다. 두 batch를 모두 제외한 모형으로 해당 batch 차이를 predict한 결과도 제시했다.</p>
<p>780개 비교는 같은 40개 batch를 공유한다. 비교 수를 독립 표본 수로 세어 검정하지 않았다.
작은 반응 차이의 사전 허용폭과 개별 시험 반복값이 없어 관측 차이만으로 동일성·낮은 감도를 판정하지 않았다.</p>
<h3 id="validation-method">1.7. 후보 성분이 실제 반응 설명에 더하는 정보</h3>
<p>후보 성분이 다른 5종 성분만으로는 얻지 못하는 반응 정보를 제공하는지 알아보기 위해, 나머지 5종·5종+forsythoside A·5종+isochlorogenic acid B·7종의 모형을 비교했다.
나머지 5종은 chlorogenic acid, rutin, phillyrin, isochlorogenic acid C, caffeic acid다.
각 batch를 제외한 나머지 39개 batch에서 평균·표준편차·모형을 구하고 제외 batch의 potency를 predict하는 leave-one-out(LOO) 검증을 적용했다.
학습 자료 평균만 사용하는 오차제곱합을 기준으로 Q²=1−모형 오차제곱합/평균 기준 오차제곱합을 계산했다.
이때 평균 기준의 prediction은 전체 40개 batch의 평균이 아니라, 매번 제외 batch를 빼고 구한 39개 batch의 평균이다.
다른 5종 모형을 기준으로 할 때는 분모를 해당 모형의 LOO 오차제곱합으로 바꿨다. Q²가 0보다 크면 해당 기준보다 오차제곱합이 작고, 음수이면 크다.
따라서 이 보고서의 Q²는 전체 자료를 적합한 뒤 계산하는 R²와 다르다.
root mean square error(RMSE)는 40개 제외 batch의 오차제곱을 평균한 뒤 제곱근을 취한 값으로, 단위는 potency와 같은 U/µg다.</p>
<p>대표 λ=1뿐 아니라 앞서 제시한 6개 λ를 모두 비교했다. 후보가 사전에 독립 표본에서 선정된 것은 아니므로 LOO는 기존 후보에 대한 내부 검증이다.
성분 추가가 오차를 줄여도 두 성분의 실제 독립 약리작용이나 상쇄 기전이 검증되는 것은 아니다.</p></section>'''
    return text
