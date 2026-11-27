"""Result-specific reading guides connecting plotted quantities to the research question."""
import json
import pandas as pd
from report_tools import number as f, table, figure


def results(output):
    split=pd.read_csv(output/'fixed_coefficients_covariance_split.csv')
    beta=pd.read_csv(output/'coefficients.csv').set_index('feature').coefficient
    boot=json.loads((output/'bootstrap_summary.json').read_text())
    scenarios=pd.read_csv(output/'sensitivity_models.csv')
    exclusion=pd.read_csv(output/'leave_one_or_two_batches_out.csv')
    contrasts=pd.read_csv(output/'all_780_observed_batch_contrasts.csv')
    chosen=contrasts[(contrasts.other5_standardized_RMS<=.5)&contrasts.opposite_content_change&
                     contrasts.candidate_each_change_at_least_half_SD].sort_values('other5_standardized_RMS')
    cv=pd.read_csv(output/'cross_validation_summary.csv')
    main_cv=cv[cv.alpha==1].set_index('model')
    nneg=int((scenarios.pair_term<0).sum())
    reduction=100*(1-split.iloc[0].pair_sum_variance/split.iloc[0].pair_diagonal_variance)
    t='<section id="results"><h2>2. Results</h2><section id="composition"><h3>2.1. 상쇄 방향이 나타나는 조성 변화</h3>'
    t+=f'''<p>후보 성분쌍의 계산을 재현한 뒤, 같은 coefficients를 유지하면서 7종 성분의 농도 합과 연결된 차이와 나머지 조성 차이를 나눴다.
이 비교에서는 coefficients의 재추정 때문에 생기는 부호 변화 없이, 어떤 함량 변동이 상쇄에 기여하는지 읽을 수 있다.</p>
<p>40개 batch에서 후보의 함량 covariance는 −0.154175 (mg/g)², forsythoside A와 isochlorogenic acid B의 coefficients는 각각
{f(beta['forsythoside_A'],6)}와 {f(beta['isochlorogenic_acid_B'],6)} (U/µg)/(mg/g)였다.
7종 자료의 rank는 7, 표준화 함량의 condition number는 3.67로 기존 값과 일치했다.
rank는 서로 구별되는 선형 정보의 수이고 condition number는 성분들의 변화가 얼마나 중첩되는지 평가하는 값이다.</p>'''
    t+=figure(output,'fig1_composition','fig1','그림 1. 관측 함량과 고정한 coefficients에 따른 성분쌍의 보완 관계. '
        'a는 40개 batch의 실제 함량(mg/g), b는 평균 대비 함량 차이에 기존 coefficients를 곱한 potency prediction 변화(U/µg)다. '
        'c는 같은 coefficients로 분해한 성분쌍 항, d는 각 변동에서 두 성분의 합의 predicted variance다. d의 세로축은 (U/µg)² 값을 1,000으로 나눠 표시한다. '
        '출처: 원논문 Table 3·보충 Table S3 및 이번 fixed_coefficients_covariance_split.csv. 점은 batch이며 새 시험 반복이 아니다.')
    t+='''<p><strong>그림 1a–b.</strong> a의 함량 점들이 넓게 흩어져 있으므로 두 성분이 모든 batch에서 일정한 비율로 반대로 변한 것은 아니다.
b는 같은 점을 각 성분의 반응 단위로 환산한 그림이며 독립적인 새 측정이 아니다.
각 점의 가로·세로 값이 서로 반대 부호이면 두 성분의 prediction 변화가 보완된다. 두 값의 합이 0인 직선에 가까울수록 해당 batch에서 남는 합의 절대값이 작다.
점들이 직선 위에 모여 있는 것은 아니므로 모든 batch의 반응 차이가 사라지는 관계는 아니다.</p>'''
    shown=split.copy()
    shown['component']= ['관측한 batch 차이 전체','7종 성분 mg/g 합과 연결된 차이','합과의 선형 관계를 뺀 조성 차이']
    shown['covariance']=shown.covariance.map(lambda x:f'{x:.6f}')
    t+=table(shown,[('component','비교한 변동'),('covariance','함량 covariance (mg/g)²'),
                    ('pair_term','성분쌍 항 (U/µg)²'),('pair_diagonal_variance','covariance 항 제외 시 두 성분의 variance'),
                    ('pair_sum_variance','관측 covariance 반영 시 두 성분 합의 variance')],
        '표 2. 원래 coefficients를 고정한 성분쌍 항의 분해. n=40, 모든 variance 열의 단위는 (U/µg)²다. 두 부분의 합은 관측한 batch 차이 전체의 값과 같다.','table2')
    t+=f'''<p><strong>그림 1c.</strong> 관측한 후보 항 −2,688.09(파란색)는 농도 합과 연결된 항 +1,208.46(주황색)과
나머지 조성 차이의 항 −3,896.55(녹색)를 더한 값이다. 0보다 큰 항은 두 성분의 prediction 변동을 같은 방향으로 더하고,
0보다 작은 항은 서로 보완한다. <mark>후보의 상쇄 방향은 7종 성분의 농도가 함께 높고 낮은 차이에서 생긴 것이 아니라,
그 차이를 뺀 뒤 남는 두 성분의 상대적인 조성 변화에서 더 뚜렷했다.</mark></p>
<p><strong>그림 1d.</strong> 같은 coefficients와 각 성분의 함량 variance를 유지한 채 covariance 항만 제외한 두 성분의 predicted variance(회색)와
관측 covariance를 반영한 두 성분 합의 variance(파란색)를 비교한다.
관측한 batch 차이에서는 16,323.79에서 13,635.70 (U/µg)²로 {f(reduction)}% 작다.
농도 합과 연결된 변동에서는 관측 covariance를 반영한 값이 더 크지만, 나머지 조성 차이에서는 7,528.23에서 3,631.68로 작다.
이 비교는 두 성분의 개별 변동폭을 줄이지 않아도 반대 방향의 함량 관계가 prediction의 batch 간 차이를 줄일 수 있음을 구체화한다.</p>
<p>앞선 총농도 고려 모형의 양의 후보 항을 ‘농도 합을 빼면 상쇄 관계가 사라진다’로만 읽을 수 없는 이유도 드러난다.
원래 coefficients를 유지하면 나머지 조성의 후보 항은 음수다. 앞선 모형에서는 분석 대상 변동뿐 아니라 coefficients의 표현도 달라졌기 때문이다.
실제 개별 성분의 작용이 농도 합 조건에 따라 뒤집힌다는 설명은 이 비교로 확인한 사실이 아니다.
다만 합에 후보 성분 자체가 들어 있어 나머지 조성의 음의 관계에는 합을 일정하게 고려한 수학적 제약도 포함된다.
이번 분해의 의의는 관측한 음의 후보 항이 어떤 성분 변동의 합인지 설명하는 데 있으며, 별개의 생물학적 증거를 추가한 것은 아니다.</p></section>
<section id="uncertainty"><h3>2.2. 어떤 표본 구성에서 방향이 달라지는가</h3>
<p>{len(scenarios)}개 반응·기준시료·regularization 조건 중 {nneg}개에서 후보 항이 음수였다.
대표 모형에서 한 batch씩 제외한 40개 조건과 두 batch씩 제외한 780개 조건도 모두 음수였다.
두 batch 제외의 후보 항 범위는 {f(exclusion[exclusion.n_excluded==2].pair_term.min())}~{f(exclusion[exclusion.n_excluded==2].pair_term.max())} (U/µg)²였다.
특정 batch 하나나 두 개를 제외한다고 후보 방향이 사라지지는 않았다.</p>'''
    t+=figure(output,'fig2_bootstrap','fig2','그림 2. 관측 batch 재표집에서 후보 항의 불확실성을 만드는 관계. '
        'a는 S40 포함 10,000회에서 covariance와 coefficients 곱의 공동 분포, b는 S40 포함·제외 각 10,000회의 후보 항 분포, '
        'c는 S40 포함·제외의 각 부호 조합 비율, d는 S40 포함 재표집에서 후보 항이 음수가 아닌 경우와 음수인 경우의 batch별 평균 출현 횟수 차이다. '
        'a의 세로축은 coefficients 곱을 10,000으로, b의 가로축은 성분쌍 항을 1,000으로 나눠 표시한다. '
        '출처: 이번 bootstrap CSV·bootstrap_summary.json. 색과 분포는 재표집 결과이며 생물학적 독립 반복이 아니다.')
    counts=boot[0]['sign_counts']
    rows=pd.DataFrame([
        dict(sign='함량 covariance 음수 · coefficients 곱 양수',count=counts['cov_negative__beta_product_positive'],meaning='원래 후보와 같은 부호 조합, 음의 항'),
        dict(sign='함량 covariance 양수 · coefficients 곱 양수',count=counts['cov_positive__beta_product_positive'],meaning='함량 관계가 같은 방향이어서 양의 항'),
        dict(sign='함량 covariance 음수 · coefficients 곱 음수',count=counts['cov_negative__beta_product_negative'],meaning='coefficients 부호가 달라져 양의 항'),
        dict(sign='함량 covariance 양수 · coefficients 곱 음수',count=counts['cov_positive__beta_product_negative'],meaning='다른 부호 조합으로 음의 항')])
    t+=table(rows,[('sign','재표집에서의 공동 부호'),('count','10,000회 중 횟수'),('meaning','후보 항의 방향')],
              '표 3. S40 포함 재표집의 공동 부호. 각 재표집은 40개 batch 행을 복원 추출한다. 재표집 비율은 후보가 참일 확률이 아니다.','table3')
    t+=f'''<p><strong>그림 2a·c.</strong> 후보 항이 음수인 재표집은 {boot[0]['fraction_pair_negative']*100:.2f}%였다.
음수가 아닌 1,364회 중 1,217회에서는 coefficients 곱은 양수인데 함량 covariance가 양수였다.
이는 부호가 달라진 재표집의 {1217/1364*100:.2f}%다.
<mark>재표집에서 후보 방향이 사라지는 주된 양상은 두 성분의 추정 반응 방향이 반대로 바뀌는 경우보다,
두 함량이 반대 방향으로 달라지는 관계가 유지되지 않는 경우였다.</mark>
a의 세로 0선 오른쪽이면서 가로 0선 위인 점들이 그 경우에 해당한다. 다른 부호 조합도 <a href="#table3">표 3</a>에 모두 제시했다.</p>
<p><strong>그림 2b.</strong> S40 포함 후보 항의 중앙 95% 참고범위는 {f(boot[0]['pair_q025'])}~{f(boot[0]['pair_q975'])} (U/µg)²로 0을 포함한다.
S40 제외에서도 음수 비율은 {boot[1]['fraction_pair_negative']*100:.2f}%이며 분포가 비슷하다.
따라서 기준 batch 한 행이 후보 방향을 단독으로 결정했다기보다 여러 batch의 구성 비중이 바뀌는 데 따른 불확실성이 남는다.
S40을 제외해도 다른 batch의 potency가 S40과 비교해 계산된 사실은 바뀌지 않는다.</p>
<p><strong>그림 2d.</strong> 후보 항이 음수가 아닌 재표집의 평균 출현 횟수에서 음수인 재표집의 횟수를 뺀 값이다.
batch 번호 S05·S16·S34의 차이는 양수로, 후보 항이 음수가 아닌 재표집에서 더 자주 등장했다. S08·S31 등의 차이는 음수로 덜 자주 등장했다.
S05·S16은 두 후보 함량이 모두 평균보다 낮고 S34는 모두 평균보다 높아, 함량 covariance에 양의 방향으로 기여하는 batch다.
반면 S08·S31은 한 성분은 높고 다른 성분은 낮은 경우다.
특정 batch를 오류로 판정하거나 제외한 결과가 아니라, 어떤 조성의 비중이 부호 변화와 함께 달라지는지를 설명한다.</p>
<p>단일·이중 제외에서 음수가 유지되는 것과 bootstrap의 0 포함 범위는 모순이 아니다.
앞선 비교는 batch 대부분을 한 번씩 유지하며 일부만 빼지만, bootstrap은 같은 batch를 반복 포함하고 다른 batch를 여러 개 빠뜨릴 수 있다.
기존 요약과 이번 재실행의 최대 수치 차이는 {boot[0]['max_difference_from_saved_summary']:.2e}였으며 부호 비율은 일치했다.</p></section>
<section id="observed"><h3>2.3. 다른 성분이 비슷한 batch에서도 실제 반응 차이가 작은가</h3>
<p>두 성분에 따른 prediction 변화가 보완된다는 계산을 실제 potency 차이와 연결하려면 다른 성분의 차이도 함께 확인해야 한다.
나머지 5종 성분의 RMS 거리가 0.5 이하인 관측 비교는 26개였다. 그중 후보 성분이 반대 방향으로 달라지고 각 차이가 0.5 표준편차 이상인 비교는
8개로, 서로 다른 14개 batch를 사용한다. RMS≤0.25에서는 비교 가능한 조합이 없었다.</p>'''
    t+=figure(output,'fig3_observed','fig3','그림 3. 실제 측정한 batch 비교에서 후보 성분의 prediction 변화와 관측 potency 차이. '
        'a는 8개 비교의 후보 성분별 기여와 그 합, b는 같은 비교의 7종 모형 prediction 차이와 실제 potency 차이, '
        'c는 두 batch를 모두 제외한 38개 batch로 적합한 모형의 prediction 차이와 실제 차이다. 다른 5종 함량이 가까운 26개 비교를 회색으로, 그중 후보 함량이 반대 방향으로 달라지는 8개 비교를 주홍색으로 덧그렸다. '
        '모든 변화는 오른쪽 batch에서 왼쪽 batch의 값을 뺀 값이며 단위는 U/µg다. a·b의 순서는 다른 5종 성분의 RMS 거리가 작은 순서다. '
        'c의 점선은 두 차이가 일치하는 직선이다. 출처: S3·Table 3 및 all_780_observed_batch_contrasts.csv.')
    t+=table(chosen,[('batch_i','출발 batch'),('batch_j','비교 batch'),
        ('other5_standardized_RMS','나머지 5종 RMS 거리'),('pair_prediction_change','두 성분 합의 prediction 변화'),
        ('full_prediction_change','7종 prediction 변화'),('observed_potency_change','관측 potency 변화')],
        '표 4. 함량 조건으로 선택한 8개 비교 전부. 단위: RMS 거리 외 U/µg. 같은 batch가 여러 비교에 등장하므로 독립 반복이 아니다.','table4')
    t+='''<p><strong>그림 3a.</strong> forsythoside A의 prediction 변화(주황색)와 isochlorogenic acid B의 변화(녹색)는 0선의 반대편에 놓인다.
성분별 변화가 각각 크더라도 합(파란색 마름모)이 0에 가까우면 모형에서 두 변화가 보완되는 비교다.
예를 들어 S17→S24에서는 −87.95와 +97.74가 더해져 +9.79 U/µg가 남는다.
두 성분의 변화가 모두 작아서 합도 작은 경우와 구별하기 위해 각 함량 차이가 0.5 표준편차 이상인 조건을 사용했다.
이는 모형에서의 보완을 보여 주며 실제 성분의 개별 감도를 직접 측정한 결과는 아니다.</p>
<p><strong>그림 3b.</strong> S17→S24의 7종 prediction 차이(파란색)는 +11.01이지만 관측 potency 차이(주홍색)는 +243이다.
S26→S34에서도 prediction 차이 +50.03과 관측 차이 −341은 다르다.
반대로 S03→S38의 관측 차이는 −3으로 작지만 모형의 두 성분 합의 변화는 +105.66이다.
<mark>후보 성분의 prediction 변화가 보완되는 비교가 곧 실제 potency도 비슷한 비교인 것은 아니었다.
또한 실제 potency 차이가 작다는 사실만으로 이 성분쌍의 상쇄 때문이라고 설명할 수 없었다.</mark></p>
<p><strong>그림 3c.</strong> 다른 5종 함량의 RMS 거리가 0.5 이하인 26개 비교(회색) 중 후보 함량이 반대 방향으로 각각 0.5 표준편차 이상 다른 8개 비교(주홍색)를 구별한다.
가로축은 각 비교의 두 batch를 모두 제외하고 적합한 7종 모형의 prediction 차이, 세로축은 실제 potency 차이다.
모형의 prediction과 관측값이 같다면 점선 위에 놓여야 하지만, 후보 8개 비교에서도 점선에서 벗어난 점이 남는다.
모형을 적합할 때 같은 두 batch의 반응을 사용했기 때문에 생기는 낙관성을 줄인 비교다.
다른 5종 성분도 완전히 같지는 않으며 미정량 성분과 시험 오차가 남을 수 있어, 이 패널이 독립 성분 조작 실험을 대신하지는 않는다.</p>'''
    thresholds=pd.read_csv(output/'observed_batch_contrast_summary.csv')
    thresholds=thresholds[thresholds.scope=='opposite_and_each_half_SD']
    t+=table(thresholds,[('other5_distance_cutoff','다른 5종 RMS 허용 거리'),('batch_pairs','조건에 맞는 비교 수'),
        ('distinct_batches','서로 다른 batch 수'),('median_cancellation_fraction','모형 상쇄 정도 중앙값'),
        ('median_absolute_observed_change','관측 차이 절대값 중앙값 (U/µg)')],
        '표 5. 근접 조건에 대한 민감도. 모형 상쇄 정도는 두 성분 기여 합이 각 기여 절대값 합보다 작은 비율이며 실제 variance 감소율이 아니다.','table5')
    t+='''<p>거리 조건 0.5·0.75·1.0에서 관측 차이 절대값의 중앙값은 각각 155·168·170 U/µg였다.
0.5 조건의 범위는 3~341 U/µg였다. 조건을 조금 넓힌다고 관측 반응이 한결같이 비슷해지는 결과는 아니다.
같은 배경에서 후보 성분만 바꾼 실제 반응표가 왜 필요한지, 현재 자료에서 그 비교가 얼마나 가까이 가능한지가 드러난다.</p></section>
<section id="validation"><h3>2.4. 두 성분이 실제 potency 설명에 더하는 정보</h3>
<p>상쇄 방향의 계산이 potency와 관계없는 함량 구조만 보여 주는지 평가하기 위해 후보 성분을 넣었을 때 제외 batch의 오차가 줄어드는지 확인했다.
다른 5종 성분만 사용하는 모형과 각 후보 성분을 추가한 모형을 같은 LOO 조건에서 비교했다.</p>'''
    t+=figure(output,'fig4_validation','fig4','그림 4. 후보 성분의 potency prediction 정보. '
        'a는 학습 자료 평균을 기준으로 한 LOO Q², b는 다른 5종 모형을 기준으로 한 LOO Q², c는 λ=1인 7종 모형의 관측 potency와 LOO prediction이다. '
        'a·b의 가로축은 등간격으로 표시한 regularization parameter 범주이며 농도·시간이 아니다. '
        '출처: cross_validation_predictions.csv·cross_validation_summary.csv. n=40. 각 학습 자료에서 표준화를 다시 계산했다.')
    displayed_cv=main_cv.loc[['other5','other5_plus_A','other5_plus_B','all7']].reset_index()
    displayed_cv['model']=['후보 이외 5종','5종 + forsythoside A','5종 + isochlorogenic acid B','7종 모두']
    t+=table(displayed_cv,[('model','사용한 성분'),('RMSE','LOO RMSE (U/µg)'),
                 ('Q2_vs_mean','Q²: 평균 기준'),('Q2_vs_other5','Q²: 다른 5종 기준')],
                 '표 6. λ=1의 후보 성분 추가 비교. n=40, 각 batch를 제외한 모형의 오차를 비교했다. RMSE는 오차제곱 평균의 제곱근이다.','table6')
    t+=f'''<p><strong>그림 4a.</strong> 7종 모형(파란색)과 다른 5종 모형(회색)의 Q²는 매번 제외 batch를 뺀 39개 batch의 평균을 같은 기준으로 사용한다.
7종 모형의 Q²가 모든 6개 λ에서 더 크므로, 후보 성분을 추가했을 때 제외 batch의 오차제곱합이 작았다.
<strong>그림 4b.</strong> 이 패널은 다른 5종 모형의 곡선을 다시 그린 것이 아니라, 그 모형의 LOO 오차제곱합을 기준으로 추가 성분의 이득을 나타낸다.
0선은 다른 5종 모형과 오차제곱합이 같다는 뜻이다. 7종 모형의 점(파란색)이 모든 λ에서 0보다 위에 있어 같은 개선 방향을 읽을 수 있다.
λ=1에서 RMSE는 {f(main_cv.loc['other5','RMSE'])}에서 {f(main_cv.loc['all7','RMSE'])} U/µg로 작아졌고,
다른 5종 모형 대비 오차제곱합은 {main_cv.loc['all7','Q2_vs_other5']*100:.2f}% 작았다.
forsythoside A만 추가한 모형(주황색)과 isochlorogenic acid B만 추가한 모형(녹색)보다 두 성분을 함께 사용한 이득이 더 컸다.
<mark>후보 성분쌍은 나머지 5종 성분만으로 얻는 설명에 더해, 모형 적합에 사용하지 않은 batch의 COX-2 potency 차이를 설명하는 정보를 제공했다.</mark>
이 결과는 후보를 더 살펴볼 근거지만 모형의 설명 이득이 곧 생물학적 상승작용이나 상쇄 기전이라는 뜻은 아니다.</p>
<p><strong>그림 4c.</strong> 각 점은 batch 하나이며, 가로축은 실제 potency, 세로축은 해당 batch를 제외한 모형의 prediction이다. 점선에 가까울수록 두 값의 차이가 작다.
그림 4a에서 확인한 평균 기준 대비 오차제곱합 감소는 λ=1에서 27.40%다. 이 패널은 그 평균적인 개선 뒤에도 어떤 batch에서는 오차가 남는지 보여 준다.
RMSE가 약 202 U/µg이고 점들이 일치선에서 벗어나므로 개별 batch의 실제 반응에는 상당한 오차가 남는다.
따라서 두 성분이 반응 정보와 연결된다는 결과와, 두 성분으로 실제 반응의 안정화를 설명할 수 있다는 판단을 구별한다.</p></section>
</section><section id="interpretation"><h2>3. 통합 해석</h2>
<p><mark>연화청온캡슐의 두 후보 성분은 같은 방향의 조건부 반응 관계를 유지한 상태에서 상대적인 조성 변화가 서로 보완되는 후보이며,
그 방향은 한두 batch의 존재만으로 결정되지 않았다.</mark>
농도 합과 연결된 부분과 나머지 조성을 구별한 이번 결과는 원래 후보가 어떤 변동에서 형성되는지 더 구체적으로 설명한다.
두 성분이 제외 batch의 potency 설명에도 정보를 더했다는 점은 단순한 함량 관계만 보고 후보를 정한 경우보다 연구질문과의 연결을 보강한다.</p>
<p>다른 5종 성분이 비슷한 실제 batch를 비교하면 모형의 성분쌍 상쇄와 실제 potency 차이가 일치하지 않는 경우가 있었다.
원래 7종 모형에서도 모든 성분쌍 항의 합은 +8,839.96 (U/µg)²로, 후보의 음의 항보다 나머지 양의 기여가 더 컸다.
같은 coefficients와 성분별 variance를 유지해 covariance 항을 제외한 21,483.10보다 관측 covariance를 반영한 predicted variance 30,323.06이 크다.
즉 두 후보 성분에 배분한 반응 변화는 서로 보완되지만, 나머지 성분쌍까지 합하면 관측 조성 차이가 만드는 7종 prediction의 batch 간 차이는 오히려 커진다.
특정 성분쌍의 보완 관계가 처방의 모든 성분에 의한 안정화로 이어지려면, 다른 성분들의 관계도 함께 따져야 한다는 결과다.</p>
<p>실제 potency의 batch 간 차이 중 함량 모형이 설명한 차이와 남은 차이를 구별하려면 두 부분이 함께 어떻게 변하는지도 포함해야 한다.
residual은 같은 batch의 관측 potency에서 prediction을 뺀 값이다. 관측 potency는 prediction과 residual의 합이므로, 대표 모형의 observed variance 54,956.22 (U/µg)²는
predicted variance 30,323.06, residual variance 23,531.46, 2×prediction–residual covariance 1,101.70의 합이다.
마지막 항은 같은 곱이 제곱 전개에서 두 번 나타나므로 필요하며 ridge에서는 0일 필요가 없다.
미정량 성분·비선형 반응·측정 불확실성 중 무엇이 남은 차이를 설명하는지는 현재 값만으로 나눌 수 없다.</p>
<p>실제 상쇄와 낮은 감도를 가르는 다음 자료는, 후보 배합 주변에서 다른 성분과 시험 조건을 유지하며 forsythoside A만 바꾼 반응,
isochlorogenic acid B만 바꾼 반응, 두 성분을 반대 방향으로 함께 바꾼 반응을 같은 COX-2 시험에서 측정한 표다.
이번 mg/g 범위를 효소시험액의 µM로 바로 바꾸어 농도 조합을 제안할 수는 없다.
원논문의 Figure 6은 isochlorogenic acid B 등 일부 성분의 작용을 보여 주지만 해당 성분쌍의 독립 농도 조합별 수치표가 아니다.</p>
<p>당초 논문 전략에서는 여러 사례의 수학적 구체화를 바탕으로 한 사례를 깊이 분석하는 작업에 해당한다.
후보의 가치와 관측 반응에 남는 차이를 함께 확인했으며, 후속 자료에서는 두 성분의 개별 감도와 조성 변화에 따른 실제 반응을 연결하는 것이 우선이다.</p></section>'''
    return t
