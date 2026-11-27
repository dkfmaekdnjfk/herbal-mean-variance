"""Build the full-methods report from immutable published summaries and saved results."""
from pathlib import Path
from html import escape as h
from source import ROOT,REPORT,DEFAULT_OUT,TRANS,XML,DOCX
from report_tables import all_tables,table,link,picture,formula,inline_math

def main():
    t=all_tables();parts=[]
    plan=REPORT.parent/'PLAN 261021 성분쌍의 반응 상쇄 연구 설계.html'
    prior=REPORT.parent/'REPORT 261024 출판 자료의 Signal·Noise correlation과 본초 배합.html'
    lit=ROOT/'obsidian/02_Literature/Liu2014 복방혈전통 9배합의 성분과 혈액 유동·응고 반응.md'
    src=link(XML,'전문 XML')+' · '+link(DOCX,'공식 보충 Table S1')
    parts.append(f'''<section id="summary"><h2>1. 이번 분석이 H5에 더한 근거</h2>
<p>본초 배합의 가치를 평균 효과와 반응 variance로 함께 평가하면 선택이 달라지는지, Liu2014의 복방혈전통캡슐(CXC) 자료로 계산했다. 연구자가 조성을 달리한 9개 배합을 같은 추출물 용량으로 투여하고, 배합마다 쥐 10마리에서 측정한 11개 혈액 지표의 mean·SD를 사용했다.</p>
<p><mark>보충표의 관측값에서는 11개 지표 중 9개에서 variance에 두는 가중치에 따라 선택되는 배합이 달라졌다. 평균 효과만 평가하면 선택되지 않던 배합도, 평균 효과의 손실과 동물 간 반응 차이의 감소를 함께 평가하면 선택될 수 있었다.</mark></p>
<p>전혈 점도 150 s⁻¹에서는 평균 점도가 가장 작은 S2에서 S3로 바꾸면 평균은 4.90에서 4.95 mPa·s로 0.05 mPa·s 커지고, variance는 0.0900에서 0.0064 (mPa·s)²로 약 93% 작아졌다. 이 평균 차이의 불확실성은 커서 효과의 동등성을 확정할 수 없지만, 평균과 variance 사이의 구체적인 교환 관계를 제시할 수 있다.</p>
<p>H5에 대한 현재 주장은 <strong>시험된 배합들에서 평균만으로는 드러나지 않는 선택 가치가 관측되며, 그 선택이 달라지는 평가 조건을 수치로 제시할 수 있다</strong>는 것이다. 추정 오차를 반영한 모의 선택 빈도는 지표와 가중치에 따라 달랐다. 원논문의 개선 방향을 계속 선호할지, 정상군 평균에 가까운 값을 선호할지도 일부 선택을 바꾸었다.</p>
<p class="source">역할: {link(plan,'연구 설계 H5','#hypothesis-4')}의 사례별 선택 계산. 기존 {link(prior,'Signal·Noise 보고서의 Liu2014 설계 검토','#liu')}를 이어받는다. 이번 보고서의 결과·수치는 새 분석이며 기존 문서는 수정하지 않았다.</p></section>''')

    parts.append(f'''<section id="design"><h2>2. 원논문에서 실제로 비교한 것</h2>
<h3 id="experiment">2.1 배합·투여·측정과 관측 단위</h3>
<p>원논문은 삼칠(PN), 황기(RA), 현삼(RS), 단삼(SM)의 투입 비율을 uniform design으로 달리해 S1–S9를 제조했다. <strong>S1–S9는 서로 다른 조성으로 제조한 배합의 번호</strong>다. 삼칠은 50% ethanol로 따로 추출하고, 나머지 본초는 함께 50% ethanol로 추출한 뒤 추출물을 합쳤다. Table 1의 본초 비율은 아래와 같다. 현삼 열은 원표에서 RC로 표기되어 있으나 본문에서는 RS로 설명한다.</p>
{t['herbs']}
<p>수컷 Sprague–Dawley 쥐 130마리를 정상 Control군, 혈액 정체 Model군, 두 종류의 양성 대조군과 9개 배합군에 무작위 배정했다. 군당 10마리였고 CXC 추출물은 모두 1,520 mg/kg/day로 투여했다. 10일간 투여 후 adrenaline과 저온 자극으로 혈액 정체를 유도했으며, 이후 마지막 투여와 채혈을 실시했다. 정상군에는 혈액 정체 유도 처치를 하지 않았다. 추출물의 질량을 같게 투여했으므로, 배합 사이에서 개별 본초의 투여량이 같다는 뜻은 아니다.</p>
<p>채취한 혈액과 혈장을 이용해 전혈·혈장 점도, 응고 시간, 적혈구 관련 지수, ADP로 유도한 혈소판 응집을 측정했다. <strong>이번 variance는 같은 배합을 받은 쥐 사이에서 관측된 반응의 variance</strong>다. 배합 평균 9개 사이의 variance와 구분한다. 동물의 생리적 차이와 실험·측정 과정의 차이가 함께 들어 있으며, 공개 요약표만으로 각 원인의 몫을 분리하지 않는다.</p>
<p class="source">원문 Methods 2, 4–7; Table 1; Table S1. {src}. {link(lit,'Literature 노트')}.</p>
<h3 id="endpoints">2.2 11개 지표의 의미와 개선 방향</h3>
<p>원문의 지표 설명, Methods 8의 방향 변환, Results의 해석, 정상군과 Model군의 차이를 함께 대조했다. 감소가 개선인 지표는 방향을 −1, 증가가 개선인 지표는 +1로 설정했다. RCEI는 원문이 적혈구 응집과 관련지어 설명한 전기영동 지수이며, 이 실험에서는 증가를 유리하게 평가했다.</p>
{t['endpoints']}
<p>PT·APTT를 늘리거나 혈소판 응집을 줄이는 방향은 이 혈액 정체 실험에서의 평가 방향이다. 정상군 평균을 넘어서도 그 방향을 계속 선호할지는 별도의 평가 선택이므로, 정상군 평균과의 거리로 평균을 평가하는 비교를 추가했다. MPAR은 Table S1에 단위가 없어 원표 숫자 척도를 유지했다. 지수의 variance 역시 해당 지수 척도의 제곱으로 표시한다.</p>
<h3 id="source-audit">2.3 원표 대조와 입력 선택</h3>
<p>기존 전사표의 13개 군 × 11개 지표, 총 143개 mean·SD 셀과 투여량을 공식 Table S1에 전수 대조했고 일치했다. 선택 계산에는 S1–S9의 99개 셀을 사용했다. 정상군·Model군은 해석과 평균 평가의 기준으로 사용했다. 대조약은 본초 배합의 선택 후보에 포함하지 않았다.</p>
<p><strong>공식 원표를 재확인해 APTT 불일치가 원논문에 있음을 확인했다.</strong> 2026-10-26 재다운로드한 Table S1은 보존 파일과 SHA-256이 같고, S7은 13.45±1.37 s다. 공식 Table 4 이미지에도 1.0469가 인쇄돼 있다. Table S1의 9개 평균으로 정규화하면 S7은 약 1.0095이며, 인쇄값의 반올림 오차로도 이 차이는 설명되지 않는다. 다른 8개 평균과 Table 4의 S7 값을 고정해 역산하면 약 14.0138 s가 된다. 어느 표가 원측정값을 정확히 담았는지는 저자의 자료 확인이 필요하다.</p>
<p><strong>APTT의 최우선 배합은 달라질 수 있지만, 평균과 variance를 함께 평가하면 선택이 달라진다는 결과는 유지된다.</strong> S7의 SD와 다른 값을 고정하고 S7 평균을 14.01 s·14.02 s·역산값으로 각각 가정하면, 평균만 평가할 때의 선택은 S5에서 S7로 바뀐다. 이 가정들에서도 11개 중 9개 지표에서 variance 가중치에 따라 선택이 달라졌다. APTT를 제외한 10개 중 8개에서도 같은 현상이 나타나며 WBV150의 결과는 그대로다. 역산 평균은 실측값으로 교체하지 않았고, 본 보고서의 기존 수치·그림·bootstrap은 Table S1 입력을 유지한다. 원표 대조와 조건부 선택은 {link(ROOT/'obsidian/03_Experiments/EXP 261026c 복방혈전통 APTT 원표 불일치와 선택 영향.md','확인 기록')}·{link(DEFAULT_OUT/'aptt_audit/conditional_choices.csv','APTT 선택 비교')}·{link(DEFAULT_OUT/'source_table_audit.csv','전체 정규화 대조표')}에서 확인할 수 있다.</p></section>''')

    eq=formula(r'\widehat U_i(\lambda)=d(\bar y_i-\bar y_{\mathrm{Model}})-\lambda s_i^2,\quad\lambda\ge0',
        '<msub><mover><mi>U</mi><mo>^</mo></mover><mi>i</mi></msub><mo>(</mo><mi>λ</mi><mo>)</mo><mo>=</mo><mi>d</mi><mo>(</mo><msub><mover><mi>y</mi><mo>¯</mo></mover><mi>i</mi></msub><mo>−</mo><msub><mover><mi>y</mi><mo>¯</mo></mover><mtext>Model</mtext></msub><mo>)</mo><mo>−</mo><mi>λ</mi><msubsup><mi>s</mi><mi>i</mi><mn>2</mn></msubsup><mo>,</mo><mspace width="1em"/><mi>λ</mi><mo>≥</mo><mn>0</mn>')
    eq_alt=formula(r'M_i=-|\bar y_i-\bar y_{\mathrm{Control}}|,\quad\widehat U_i=M_i-\lambda s_i^2',
        '<msub><mi>M</mi><mi>i</mi></msub><mo>=</mo><mo>−</mo><mo>|</mo><msub><mover><mi>y</mi><mo>¯</mo></mover><mi>i</mi></msub><mo>−</mo><msub><mover><mi>y</mi><mo>¯</mo></mover><mtext>Control</mtext></msub><mo>|</mo><mo>,</mo><mspace width="1em"/><msub><mover><mi>U</mi><mo>^</mo></mover><mi>i</mi></msub><mo>=</mo><msub><mi>M</mi><mi>i</mi></msub><mo>−</mo><mi>λ</mi><msubsup><mi>s</mi><mi>i</mi><mn>2</mn></msubsup>')
    parts.append(f'''<section id="methods"><h2>3. 평균·variance와 배합 선택의 계산</h2>
<h3 id="utility">3.1 평균과 variance의 평가식</h3>
<p>각 지표에서 9개 배합을 모두 비교했다. 각 배합의 평균은 원표 mean, variance는 SD의 제곱이다. 평균 효과와 variance의 평가식은 연구 초안의 효용함수를 이 실험의 지표 방향에 맞추어 다음과 같이 적용했다.</p>
{eq}
<p>배합 번호 i는 S1–S9를 가리키며, 평균 반응은 ȳ, 동물 간 SD는 s로 표시했다. 평가 점수 Û는 원표에서 추정한 평균 개선량에서 variance에 대한 차감액을 뺀 값이다. 배합 평균에서 Model군 평균을 뺀 뒤 개선 방향 d를 곱하면 개선량이 된다. λ는 variance가 한 단위 커질 때 평균 개선량을 얼마나 차감할지 정하는 가중치다. λ=0이면 평균만 평가하고, λ가 커지면 variance가 작은 배합에 더 큰 가치를 둔다. λ의 단위는 해당 지표 단위의 역수다. 특정 선호값을 가정해 고정하지 않고, 0 이상의 모든 λ에서 어떤 배합의 점수가 최대인지 계산했다.</p>
<p>Model군 평균은 모든 배합에 공통으로 더해지는 상수이므로 이 선택 순위에서 소거된다. 원논문의 역수 변환과 9개 평균 대비 정규화는 사용하지 않았다. 개선 방향만 선형으로 반영했으므로 variance는 원래 반응의 SD²와 동일하다. 11개 지표는 단위와 생물학적 의미가 다르고 같은 동물에서 함께 측정되어 서로 상관될 수 있다. 지표별로 계산하며 합산 점수나 지표 간 독립성을 가정한 검정을 만들지 않았다.</p>
<h3 id="selection-method">3.2 선택이 바뀌는 모든 가중치</h3>
<p>각 후보에 대해 ‘그 후보의 평균 개선량 − λ × variance’가 나머지 8개 후보보다 크거나 같은 λ 구간을 부등식으로 구했다. 두 후보의 점수가 같아지는 λ는 평균 개선량 차이를 variance 차이로 나눈 값이다. 점수가 교차하더라도 다른 후보가 더 높은 점수를 가지면 선택이 바뀌는 경계가 되지 않으므로, 모든 9개 후보를 동시에 대조했다.</p>
<p>경계에서는 두 후보가 동률이다. 표의 경계값은 읽기 위해 반올림했고, CSV에는 더 많은 자릿수를 보존했다. 인쇄된 mean·SD의 정밀도는 소수 둘째 자리이므로 경계값의 많은 자릿수를 실험의 정확도로 해석하지 않는다. 여기서 허용한 후보는 실제 시험한 9개 배합이며, 시험하지 않은 배합 비율로 보간하지 않았다.</p>
<h3 id="normal-reference">3.3 정상군 평균과의 거리를 고려한 비교</h3>
{eq_alt}
<p>추가 비교에서는 정상군 평균과 배합 평균의 절대 차이가 작을수록 높은 점수를 부여하고, variance는 같은 원반응 SD²를 유지했다. 이 값은 <em>집단 평균이 정상군 평균에 얼마나 가까운가</em>를 평가한다. 동물별 정상값과의 절대편차를 평균한 값은 공개 자료로 계산하지 않았다. 정상군 평균을 선호 기준으로 삼는 것은 이번 재분석의 가정이며, 원논문이 검증한 최적 목표치는 아니다.</p>
<p class="source">평균·variance 평가의 이론: {link(ROOT/'obsidian/01_Paper/Mathematical_Principles_Optimal_Herbal_Formulation.md','교수님 초안 §3–5·§7')}. 원논문 Methods 8의 평균 변환과 이번 선택 분석은 구분했다.</p></section>''')

    parts.append(f'''<section id="results"><h2>4. 9개 배합의 관측 평균·variance와 선택</h2>
<h3 id="all-moments">4.1 11개 지표를 같은 관측 단위로 비교</h3>
<p>평균 효과에서 앞선 배합이 동물 간 variance에서도 유리한지 확인하기 위해, 모든 배합의 평균과 variance를 지표별로 함께 표시했다.</p>
{picture('figure1_mean_variance','<strong>Figure 1.</strong> 가로축은 각 혈액 지표의 배합별 평균, 세로축은 같은 배합을 받은 동물 간 variance다. 점 하나는 S1–S9 중 한 배합이며 군당 10마리다. 평균만 평가한 선택(파란색), 양의 λ에서 추가로 선택되는 배합(주황색), 어떤 유한 λ에서도 선택되지 않는 배합(회색)을 구분했다. 정상군 평균(녹색 점선)은 평균이 정상군보다 어느 방향에 있는지 확인하는 기준이다. 오차 구간은 아래 표와 Figure 3에 제시한다.','11개 지표별 9개 배합의 평균과 동물 간 variance 산점도')}
<p><mark>평균이 유리한 배합이 항상 동물 간 반응 차이도 작은 것은 아니다.</mark> WBV150의 S2는 가장 왼쪽에 있지만 S3보다 위에 있어 평균 점도는 작고 variance는 크다. 반면 WBV5의 S2와 PV120의 S5는 원논문의 방향으로 평가한 평균과 variance를 함께 고려해도 계속 선택된다. 지표마다 관측된 평균·variance 관계가 다르다는 것이 이 그림의 비교 대상이다.</p>
{t['moments']}
<h3 id="choice-results">4.2 어떤 기준에서 선택이 달라지는가</h3>
<p>관측된 평균·variance 차이가 실제 평가 점수의 차이로 이어지는 조건을 구했다. 평균 평가 기준을 바꾼 결과도 나란히 놓아, 선택 변화가 variance의 가중치와 평균 효과의 정의 중 어디에서 비롯되는지 구별했다.</p>
{picture('figure2_selection','<strong>Figure 2.</strong> 원논문의 개선 방향으로 평균을 평가한 선택 순서(파란색)와 정상군 평균에 가까운 값을 선호한 선택 순서(주황색). λ=0에서 시작해 λ가 커질 때 선택되는 배합을 왼쪽부터 표시했다. 화살표 아래 숫자는 선택이 바뀌는 λ다. 간격은 순서만 나타내며 λ의 크기를 나타내지 않는다. 각 행의 마지막 배합은 이후의 모든 유한 λ에서 선택된다. 지표별 λ의 단위가 다르므로 서로의 크기를 비교하지 않는다.','평균 평가 기준 두 가지에 따른 지표별 배합 선택 순서')}
{t['choices']}
<p>원논문 방향으로 평균을 평가하면 WBV5와 PV120을 제외한 9개 지표에서 선택이 바뀐다. 정상군 평균과의 거리로 평가하면 PV120과 EAI를 제외한 9개 지표에서 선택이 바뀐다. 평균만 평가했을 때의 선택 자체가 달라지는 지표는 WBV5, WBV30, MPAR, EAI의 4개다. WBV50은 평균만의 선택은 같지만 전환 λ가 달라진다.</p>
<p><mark>variance를 평가에 넣을 가치와, 무엇을 더 좋은 평균 효과로 볼 것인지는 함께 명시해야 한다.</mark> MPAR에서 S5를 선호하는 이유는 정상군보다 더 작은 혈소판 응집률까지 유리하게 평가하기 때문이다. 정상군 평균에 가까운 응집률을 선호하면 S1이 평균만의 선택이 된다.</p>
<p class="source">입력은 Table S1. PV120은 S4와 S5의 인쇄 SD가 모두 0.02이지만 S5의 평균이 더 유리하므로 모든 유한 λ에서 S5가 선택된다. variance만 평가하는 극한에서는 동률이다.</p></section>''')

    parts.append('''<section id="examples"><h2>5. H5를 구체화하는 사례</h2>
<h3 id="wbv150">5.1 전혈 점도 150 s⁻¹ — 평균 차이와 variance 감소의 교환</h3>
<p>S2는 4.90 ± 0.30 mPa·s, S5는 4.92 ± 0.17 mPa·s, S3는 4.95 ± 0.08 mPa·s다. variance는 각각 0.0900, 0.0289, 0.0064 (mPa·s)²다. Model군 평균은 5.32, 정상군 평균은 4.78 mPa·s이므로 세 배합의 평균은 모두 Model군보다 정상군에 가까웠다.</p>
<p>λ가 0.3273보다 작으면 S2, 0.3273–1.333이면 S5, 1.333보다 크면 S3가 선택된다. S2에서 S5로 바꿀 때 평균 점도 0.02 mPa·s의 증가를 감수하고 variance 0.0611 (mPa·s)²의 감소를 얻는다. 평균 손실을 variance 감소량으로 나눈 0.3273 (mPa·s)⁻¹이 선택 전환 기준이다.</p>
<p><mark>이 자료가 더하는 것은 ‘variance도 중요하다’는 원칙의 반복을 넘어, 특정 배합을 선택하려면 평균 효과의 손실과 반응 변동 감소를 어느 정도로 평가해야 하는지 보여주는 수치다.</mark> S2 대비 S3의 variance 비는 0.0711이고 개별 95% CI는 0.0177–0.2863이다. 평균 점도의 증가량 0.05 mPa·s의 95% CI는 −0.168–0.268 mPa·s다. 평균 효과의 유지 여부에는 이 차이의 범위와 허용할 평균 손실 기준이 함께 필요하다.</p>
<h3 id="mpar">5.2 혈소판 응집률 — 평균 평가 기준이 바꾸는 선택</h3>
<p>MPAR의 평균·variance는 S5에서 30.95·33.4084, S1에서 33.10·8.4100, S9에서 36.53·1.6129, S2에서 37.97·1.3225다. 원논문 방향으로는 응집률이 작은 S5가 평균만의 선택이다. λ를 늘리면 S1, S9, S2로 바뀐다. 정상군 평균은 33.33이므로 정상군 평균과의 거리로 평가하면 S1부터 선택된다.</p>
<p>S5에서 S1로 바꾸면 응집 억제량은 작아지지만 동물 간 variance도 약 75% 작아진다. 정상군 평균에 가까운 값을 선호하는 평가에서는 S1의 평균 자체가 더 유리해진다. 이 사례는 평균 효과의 정의를 명시해야 배합 선택의 약리학적 의미도 설명할 수 있음을 보여준다.</p>
<h3 id="rcei">5.3 RCEI — 작은 variance만 선호할 때의 평균 손실</h3>
<p>RCEI는 S5 평균 4.62에서 S3 평균 3.67로 바꾸면 variance가 0.0576에서 0.0144로 작아진다. 그러나 정상군 평균은 4.87, Model군 평균은 3.69다. λ가 약 21.99보다 크면 S3가 선택되지만, 그 평균은 Model군과 비슷하다. <mark>variance가 작은 배합을 선택했다는 사실만으로 약리 작용을 유지한 배합을 선택했다고 말할 수는 없다.</mark> H4의 평균 효과 평가가 H5의 선택 해석에 필요한 구체적인 이유다.</p></section>''')

    parts.append(f'''<section id="uncertainty"><h2>6. 불확실성을 고려하면 선택이 얼마나 유지되는가</h2>
<h3 id="uncertainty-method">6.1 요약자료에서 계산한 범위</h3>
<p>군별 독립 동물 반응이 정규분포를 따른다는 가정 아래 평균은 t 구간, variance는 χ² 구간으로 각각 개별 95% CI를 계산했다. 평균의 표준오차는 SD를 √10으로 나눈 값이고, variance 구간은 9 × SD²를 자유도 9인 χ² 분포의 97.5%·2.5% 분위수로 각각 나누어 계산한다. 군간 개선량 차이는 Welch 구간, variance 비는 자유도 9·9인 F 분포의 분위수를 이용했다.</p>
<p>선택의 불확실성은 정규 모수 bootstrap으로 평가했다. 원표 mean·SD를 각 군의 정규분포 모수로 놓고, 10마리를 다시 표집했을 때 얻을 평균과 표본variance를 50,000회 모의 추출했다. 평균은 원표 mean을 중심으로 표준편차 SD/√10인 정규분포에서, 표본variance는 SD² × χ²(9)/9에서 추출했다. 정규분포에서는 표본평균과 표본variance가 독립이므로 별도로 추출할 수 있다. 정상군 평균과의 거리를 평가할 때는 정상군 평균도 같은 방식으로 추출했다. 지표별로 시행했고 난수 seed는 261025다.</p>
<p>각 모의 추출에서 9개 배합의 점수를 비교해 가장 큰 배합을 센 비율이 <strong>모의 선택 빈도</strong>다. λ는 평균만의 선택, 관측 선택 구간 내부의 대표값, variance만의 선택을 사용했다. 유한 구간은 중간값, 마지막 구간은 경계값의 두 배와 1 중 큰 값을 사용했으며, 임상적으로 정한 선호값은 아니다. variance만의 비교는 그림·표에서 λ=∞로 표시한다.</p>
<p>공개된 값은 평균·SD여서 분포 형태와 이상치를 확인할 수 없다. 이 불확실성 평가는 정규분포 가정에 조건부이며, 모의 선택 빈도는 ‘참으로 가장 좋은 배합일 확률’이 아니다. 모든 CI는 개별 구간이다. 관측값을 본 뒤 선택한 비교들을 동시에 보장하는 구간으로 해석하지 않는다. 최대 Monte Carlo 표준오차는 약 0.22%p다.</p>
<p class="source">정규 표본의 평균·SD 구간: <a href="https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm">NIST 평균 CI</a>, <a href="https://www.itl.nist.gov/div898/handbook/prc/section2/prc231.htm">NIST SD CI</a>. 모의 추출은 같은 정규 표본 통계량의 분포를 사용한 재분석이다.</p>
<h3 id="uncertainty-results">6.2 관측 선택과 모의 선택 빈도</h3>
<p>관측 mean·SD로 정한 선택이 표본 변동에도 유지되는지, 평균·variance의 추정 구간과 모의 선택 빈도를 함께 보았다. WBV150과 MPAR을 그림으로 제시하고 모든 지표의 선택 빈도를 뒤에 수록했다.</p>
{picture('figure3_uncertainty','<strong>Figure 3.</strong> (a, b) WBV150·MPAR의 배합별 평균과 variance(파란 점), 각 값의 개별 95% CI(회색 가로·세로선), 정상군 평균(녹색 점선). (c, d) 각 λ에서 50,000회 모의 추출 중 배합이 선택된 비율(%); 진한 파란색일수록 선택 빈도가 크다. 열마다 9개 배합의 빈도 합은 100%이며 표시값은 반올림했다. WBV150은 평균 손실과 variance 감소의 교환을, MPAR은 평균 평가 기준의 차이를 구체화하기 위해 선정했다. 전체 지표 결과는 아래에 보존했다.','두 혈액 지표의 평균과 variance 구간 및 모의 배합 선택 빈도')}
<p>WBV150에서 λ=0의 관측 선택은 S2지만 모의 선택 빈도는 43.5%였다. λ=0.8303에서 관측 선택 S5의 빈도는 33.2%, λ=2.667에서 S3는 52.6%였다. variance만 평가하면 S3의 빈도는 91.9%였다. <mark>WBV150에서는 S3의 작은 variance가 비교적 일관되게 나타나지만, 평균 차이를 함께 평가한 배합 선택은 더 불확실하다.</mark></p>
<p>MPAR에서는 평균만 평가한 S5의 모의 선택 빈도가 85.2%, λ=0.2953에서 S1은 73.3%였다. λ=2.732에서 S9는 59.4%, variance만 평가할 때 S2는 59.9%였다. 이 결과는 관측값의 선택 경계뿐 아니라 어느 선택이 표본 변동에 민감한지도 함께 제시한다.</p>
{t['uncertainty']}
<details><summary>평균만의 선택과 다른 후보의 차이 · 모든 17개 비교</summary>
<p>개선량 차이가 음수면 평균 효과의 손실, variance 비가 1보다 작으면 동물 간 variance 감소다. 평균 효과의 단위는 해당 지표 단위이며 variance 비는 무차원이다. 관측 선택 구간에 등장한 후보를 사후 비교한 개별 95% CI다.</p>{t['contrasts']}</details></section>''')

    parts.append(f'''<section id="h5"><h2>7. H5에서 주장할 수 있는 것과 후속 연결</h2>
<p><mark>동일한 추출물 용량으로 시험한 복방혈전통 배합들에서는, 평균 효과의 순위와 동물 간 반응 variance의 순위가 일치하지 않았고, 두 값을 함께 평가할 때 선택이 달라지는 조건을 계산할 수 있었다.</mark> WBV150은 작은 관측 평균 차이와 큰 variance 차이가 함께 있는 사례이고, MPAR은 평균을 평가하는 약리학적 기준까지 선택에 영향을 미치는 사례다. 이것이 H5에 추가한 실측 요약자료 기반의 근거다.</p>
<p>이번 기여는 기존 평균–variance 평가식을 실제 본초 배합의 시험 결과에 적용하여 <strong>어떤 배합이, 어느 평가 조건에서, 얼마의 평균 차이와 variance 차이를 가지고 선택되는지</strong>를 밝힌 데 있다. 배합들의 선택 관계와 표본 변동에 대한 민감도를 함께 제시하여 연구의 배합 평가 주장을 구체화한다.</p>
<p>현재 자료는 배합 사이의 조성 차이와 동물 간 반응 variance를 연결한다. 기존 본초의 용량을 유지한 추가 전후 비교나 성분별 노출의 동시 측정이 없으므로, 특정 본초가 만드는 음의 covariance가 variance 감소의 원인이라는 설명에는 별도의 근거가 필요하다. 그 근거는 H3의 추가 전후 비교와 기전 설명에 해당하며, 이번 H5의 관측 선택 비교를 제시하는 선행 조건으로 두지 않는다.</p>
<p>실제 배합 선택의 권고로 발전시키려면, 중요하게 볼 지표와 허용할 평균 효과 손실을 정하고 그에 대응하는 λ 범위를 밝혀야 한다. 개별 동물 측정값이나 반복 시험은 평균·variance와 선택 경계의 불확실성을 더 정확하게 평가할 근거다. 여러 지표를 하나의 평가로 합치려면 생물학적 중요도와 동물 내 지표 간 covariance도 필요하다. 이번 계산은 11개 지표별 결과를 그대로 제공한다.</p>
<p class="source">연결: {link(plan,'H4 · 평균 효과와 안정화','#hypothesis-3')} · {link(plan,'H5 · 평균과 variance를 고려한 선택','#hypothesis-4')}. 기존 연구 전략의 사례 구체화와 평가식 적용에 해당한다.</p></section>''')

    mod=ROOT/'code/scripts/261025_cxc_mean_variance'
    files=[('원문 전문',XML),('원문 Table S1',DOCX),('보존 전사표 · 13개 군 전체',TRANS/'cxc_outcomes_all.csv'),('보존 배합표',TRANS/'cxc_herb_design.csv')]
    files += [(name+'.csv',DEFAULT_OUT/(name+'.csv')) for name in ['endpoints','moments','selection_intervals','pairwise_choices','selection_uncertainty','contrasts','source_table_audit']]
    files += [(name,mod/name) for name in ['README.md','define.md','source.py','analysis.py','run_analysis.py','figures.py','report_tables.py','make_report.py','verify.py']]
    files += [('입력·코드 hash 및 실행 환경',DEFAULT_OUT/'manifest.json'),('검산·링크 확인 결과',DEFAULT_OUT/'verification.json')]
    parts.append(f'''<section id="reproduction"><h2>8. 근거·재현·검토 기록</h2>
<h3 id="files">8.1 원문과 실제 입출력</h3>
<p>논문: Liu et al. (2014), <em>Core Bioactive Components Promoting Blood Circulation in the Traditional Chinese Medicine Compound Xueshuantong Capsule (CXC) Based on the Relevance Analysis between Chemical HPLC Fingerprint and In Vivo Biological Effects</em>. <a href="https://doi.org/10.1371/journal.pone.0112675">PLOS ONE · DOI</a>. 이번 보고서는 저장된 전문과 정식 보충표를 대조했다.</p>
{table(['자료·코드','파일'],[[label,link(path,str(path.relative_to(ROOT)))] for label,path in files])}
<h3 id="reproduce">8.2 재현 순서</h3>
<p>프로젝트 루트에서 다음을 실행한다. 계산은 Python 3, NumPy, pandas, SciPy, lxml을 사용하고, 그림에는 Matplotlib과 프로젝트의 기존 figure style을 사용한다. 정확한 버전·seed·입력 hash는 manifest에 기록했다. 코드 폴더의 README·define에 파일별 책임과 변수 뜻을 적었다.</p>
<pre>python3 code/scripts/261025_cxc_mean_variance/run_analysis.py --force
python3 code/scripts/261025_cxc_mean_variance/verify.py
python3 code/scripts/261025_cxc_mean_variance/figures.py
python3 code/scripts/261025_cxc_mean_variance/make_report.py
python3 code/scripts/261025_cxc_mean_variance/verify.py</pre>
<p><code>--force</code>는 이번 분석 결과 폴더를 재생성한다. 원문과 보존 전사표에는 쓰지 않는다. 다른 폴더에 계산하려면 <code>--out</code>을 사용한다. 보고서 생성과 기본 그림 실행은 기본 결과 폴더를 읽는다. HTML은 로컬 그림을 상대경로로 연결하므로 이 문서만 이동하면 그림 링크가 끊어진다. 수식은 MathML로 표시하며 LaTeX 원식을 함께 내장했다.</p>
<h3 id="review">8.3 반복 검토와 교정</h3>
{table(['점검 기준','발견·교정','재확인'],[
 ['원문 방법·자료 단위','배합 번호와 제조 반복을 구분하고, 추출물 용량과 개별 본초 용량을 구분했다.','Methods 2·4–8 및 Tables 1·S1 직접 대조.'],
 ['11개 지표의 방향·단위','RCEI는 증가 방향을 유지했다. MPAR에 원문에 없는 % 단위를 넣지 않았다.','Table 4 방향·Control/Model 관계 대조.'],
 ['자료 일관성','APTT S7의 본문·보충표 불일치를 기록하고 Table S1로 입력을 고정했다.','143개 mean·SD 셀과 전사표 일치; 원표 변환 대조 CSV 보존.'],
 ['가설과 해석','H5의 선택 변화와 H3의 본초 추가·상쇄 원인 설명을 구분했다. 평균 효과 동등성을 CI만으로 선언하지 않았다.','실측 요약값·가정·선택 빈도의 뜻을 본문과 캡션에서 대조.'],
 ['계산·단위','지표별 SD²와 원단위 평균으로 계산했다. 모든 λ≥0의 선택 구간과 50,000회 모의 선택을 저장했다.','별도 검산 코드에서 99개 값, 22개 선택 문제의 33,099개 λ 점·경계, 99개 빈도 분포를 확인.'],
 ['그림·링크','전체 11개 지표를 유지했다. 겹친 배합 표기를 이동하고 선택 경계 그림은 순서와 수치가 읽히도록 교정했다.','PNG 시각 검사, 저장 HTML의 로컬 파일·anchor 검사. 브라우저 조작은 하지 않았다.']])}
<p>검토 종료 기준은 모든 입력 대조·수치 검산·로컬 링크 검사 통과, 그림의 의미와 축·관측 단위 일치, H5 결론의 실측·가정 범위 일치다. 공식 원표 재확인과 APTT 평균의 조건부 선택 비교는 2026-10-26에 추가했다(§2.3). 전사 오류는 없었고, 원논문 표 중 어느 평균이 맞는지는 저자 확인이 남아 있다.</p></section>''')
    nav=[('summary','1. 핵심 결과'),('design','2. 실제 실험'),('endpoints','11개 지표'),('source-audit','원표 대조'),('methods','3. 계산 방법'),('normal-reference','평균 평가 기준'),('results','4. 전체 결과'),('choice-results','배합 선택'),('examples','5. 사례 해석'),('uncertainty','6. 불확실성'),('h5','7. H5의 주장'),('reproduction','8. 재현·검토')]
    css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:#24313b;background:#fbfaf6;font:16px/1.8 -apple-system,BlinkMacSystemFont,"Noto Sans KR",sans-serif}nav{position:fixed;left:0;top:0;bottom:0;width:215px;padding:25px 20px;border-right:1px solid #ddd;background:#f1efe8;overflow:auto}nav a{display:block;padding:4px 0;font-size:13px;color:#475762;text-decoration:none}nav strong{font-size:14px}main{margin-left:215px;max-width:1250px;padding:32px 45px 90px}header{border-bottom:2px solid #345b63;padding-bottom:18px}h1{font-size:26px;line-height:1.5;margin:0 0 8px}h2{font-size:22px;margin-top:45px}h3{font-size:18px;margin-top:28px}section,h3{scroll-margin-top:20px}p{margin:14px 0}a{color:#276673;text-underline-offset:3px}mark{background:#e9e8bd;color:inherit;padding:1px 2px}.meta,.source{color:#627079;font-size:13px}.table-wrap{overflow:auto;margin:18px 0}table{border-collapse:collapse;min-width:100%;font-size:13px;line-height:1.65}th,td{border-bottom:1px solid #d7dedc;padding:9px 11px;vertical-align:top;text-align:left}th{background:#e9eeeb;white-space:nowrap}td a{overflow-wrap:anywhere}figure{margin:24px 0}img{width:100%;height:auto;background:white}figcaption{font-size:13px;line-height:1.8;margin-top:10px}details{border-bottom:1px solid #ddd;padding:11px 0}summary{cursor:pointer;font-size:14px}pre{padding:18px;background:#eeeee7;overflow:auto;font-size:12px}.equation{overflow:auto;padding:15px 0}math{font-size:1.1em}@media(max-width:900px){nav{position:static;width:auto;border-right:0;border-bottom:1px solid #ddd}nav a{display:inline-block;margin-right:15px}main{margin:0;padding:24px 18px}h1{font-size:22px}}@media print{nav{display:none}main{margin:0;padding:0;max-width:none}details{display:block}figure,table{break-inside:avoid}a{color:inherit}}'''
    doc='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>복방혈전통 배합의 평균 반응과 variance에 따른 선택</title><style>'+css+'</style></head><body><nav><strong>복방혈전통 · H5</strong>'+''.join(f'<a href="#{i}">{label}</a>' for i,label in nav)+'</nav><main><header><h1>복방혈전통 배합의 평균 반응과 variance에 따른 선택</h1><div class="meta">Liu2014 재분석 · 2026-10-25 · 9개 배합 · 11개 지표 · 군당 10마리</div></header>'+''.join(parts)+'</main></body></html>'
    REPORT.write_text(inline_math(doc))
    print(REPORT)

if __name__=='__main__':main()
