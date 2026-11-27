---
title: "보충 Methods 초안 — 연화청온 제조 batch의 성분 함량과 COX-2 반응"
tags: [paper, supplementary-methods, figure4]
status: draft
date-created: 2026-10-30
date-modified: 2026-11-01
---

> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 보충 Methods: 연화청온 제조 batch의 성분 함량과 COX-2 반응

이 문서는 본문 Methods의 상세 분석 조건을 보존한다. 보충자료 번호는 잠정이다. 기존 모형의 상세 조건과 후속 후보 선정·분리 평가의 조건을 함께 제시한다. 원문과 코드 근거는 각 절 및 Figure 4 설계에 연결한다.

## 연화청온 제조 batch의 성분 함량과 COX-2 반응

### 출판된 함량과 효소 반응

Zhou 등이 수집한 연화청온캡슐 40개 제조 batch의 성분 함량과 COX-2 억제 potency를 같은 batch 번호로 연결하였다. 원논문 보충 Table S3의 chlorogenic acid, rutin, forsythoside A, phillyrin, isochlorogenic acid C, isochlorogenic acid B, caffeic acid 함량(mg/g)과 본문 Table 3의 potency PT(U/µg)를 사용하였다. 원저자는 성분 정량에 60% 메탄올 추출액을, 효소시험에 별도로 조제한 DMSO 추출액을 사용하였다. 따라서 함량과 potency는 같은 batch에 대응하지만 함량표의 값은 효소시험액에서 직접 측정한 성분 농도가 아니다. PT는 S40을 1,000 U/µg로 정한 기준에 대한 효소 억제 potency이며, 단일 농도의 억제율은 아니다. 분석의 관측 단위는 batch이고 각 batch의 출판 PT 한 값을 사용하였다.

보충표의 40행 × 7종 함량과 본문 Table 3의 batch별 PT를 기존 전사표와 대조하였다. 본문 표에서 S05와 S27은 상대 potency $R$에 1,000을 곱한 값과 PT가 서로 맞지 않는다. 주 분석은 출판된 PT를 그대로 사용하고 S40을 포함하였다. 별도의 기존 민감도 분석에서는 $R\times 1{,}000$ 사용과 S05·S27 제외를 검토하였다. 두 후보 성분은 기존 분석에서 선정한 forsythoside A와 isochlorogenic acid B이며, 후보 선택과 기존 결과를 알고 수행한 후속 탐색이다.

### 성분 함량과 반응을 연결한 모형

7종 성분의 함량으로 PT를 설명하는 ridge 회귀를 사용하였다. 적합에 사용하는 batch의 성분별 평균을 빼고 표본 표준편차로 나누어 함량을 표준화하였고, 반응은 평균을 뺐다. 관측값과 prediction 차이의 제곱합에 표준화된 regression coefficients의 제곱합을 더해 최소화하였으며, 대표 모형의 벌점 계수는 $\alpha=1$로 두고 절편에는 벌점을 적용하지 않았다. 추정 계수는 원래 함량 단위로 환산하였다. 각 계수는 다른 정량 성분을 함께 고려한 모형의 관계이며 성분 하나를 독립적으로 조절한 실험의 반응 기울기는 아니다.

두 후보 성분의 계수를 각각 $\beta_A$, $\beta_B$, batch별 함량을 $c_A$, $c_B$라 하면, 두 성분의 **모형상 기여 합**에 대한 표본 variance는 다음과 같다.

$$
\operatorname{Var}(\beta_A c_A+\beta_B c_B)
=\beta_A^2\operatorname{Var}(c_A)+\beta_B^2\operatorname{Var}(c_B)
+2\beta_A\beta_B\operatorname{Cov}(c_A,c_B).
$$

variance와 covariance는 batch 간 표본값으로 계산하며 분모는 $n-1$이다. Figure 4b의 두 계산에서는 출판 PT·S40 포함·α=1의 전체 40개 batch 적합에서 얻은 coefficients와 두 성분 각각의 함량 variance를 고정했다. 두 성분 사이 covariance 항을 0으로 놓은 값은 실제 비교군의 측정값이 아니라 같은 모형의 계산 기준이다.

### 후보 성분쌍·전체 성분쌍과 실측 variance의 대응

전체 모형의 potency prediction을 $\widehat{PT}=\beta_0+\sum_{j=1}^{7}\beta_j c_j$라 하면, 같은 40개 batch에서 다음 항등식이 성립한다.

$$
\operatorname{Var}(\widehat{PT})
=\sum_{j=1}^{7}\beta_j^2\operatorname{Var}(c_j)
+\sum_{j<k}2\beta_j\beta_k\operatorname{Cov}(c_j,c_k).
$$

Figure 4c의 후보 항 $2\beta_A\beta_B\operatorname{Cov}(c_A,c_B)$은 오른쪽 두 번째 합의 21개 항 중 하나다. 첫 번째 합은 각 성분의 함량 variance와 coefficients를 유지하면서 성분 사이 covariance 항을 모두 0으로 둔 계산 기준이다. 21쌍 합을 더하면 관측된 성분 공변동을 반영한 전체 predicted variance가 된다. covariance를 0으로 둔 계산을 독립성이 실험으로 확인된 시료나 실제 제조 가능한 처방으로 해석하지 않는다.

실측 PT와 모형을 연결하기 위해 같은 전체 적합에서 $e_i=PT_i-\widehat{PT}_i$를 residual로 정의하였다. 따라서 실측 variance의 분해에는 다음 세 항이 필요하다.

$$
\operatorname{Var}(PT)
=\operatorname{Var}(\widehat{PT})
+\operatorname{Var}(e)
+2\operatorname{Cov}(\widehat{PT},e).
$$

ridge 적합에서는 prediction과 residual이 직교한다고 가정하지 않고 마지막 항을 유지하였다. `model_audit.py`의 decomposition은 이 항을 별도로 저장하고 세 항의 합이 실측 sample variance와 일치하는지 확인한다. residual은 출판 PT와 모형 prediction의 차이이며 특정 생물학적 변동이나 측정 오차만을 분리한 값은 아니다.

기존 analysis_metadata.json의 main_model, sensitivity_models.csv의 출판 PT·S40 포함·α=1 행 및 fixed_coefficients_covariance_split.csv의 all_batch_differences 행에 저장된 값은 아래와 같다. 단위는 모두 10³ (U/µg)²이고 소수 셋째 자리로 표시하였다. Figure 4b,c의 막대 표시는 소수 둘째 자리 반올림이다.

| 계산 대상 | 같은 모형에서의 값 | 역할 |
|---|---:|---|
| 후보 두 성분의 covariance 항 제외 기여 합 variance | 16.324 | 두 후보 coefficients·각 함량 variance 고정 기준 |
| 후보 한 쌍의 항 | −2.688 | 후보 두 성분의 공변동이 더하는 양 |
| 후보 두 성분의 관측 covariance 포함 기여 합 variance | 13.636 | 위 두 값의 합, Figure 4b |
| 7종 성분의 covariance 항 전체 제외 variance | 21.483 | 전체 모형의 성분별 대각 항 합 |
| 후보를 포함한 전체 21쌍 항의 합 | +8.840 | 전체 성분 공변동이 더하는 양, Figure 4c |
| 7종 성분 모형의 predicted variance | 30.323 | 전체 대각 항 합과 21쌍 합의 합 |
| residual variance | 23.531 | 같은 40개 batch 적합의 PT−prediction |
| prediction–residual covariance의 두 배 | +1.102 | ridge에서 유지한 교차 항 |
| 출판 PT의 실측 sample variance | 54.956 | predicted variance·residual variance·교차 항의 합 |

이 분해는 동일한 처방의 제조 batch 간 함량 관계와 효소 potency의 대응을 다룬다. 후보 한 쌍의 음의 항, 전체 성분쌍 합의 부호, 실측 PT의 variance를 구별하여, 실제 본초 추가로 반응 variance가 달라지는 연구질문에 연결할 성분 관계와 아직 필요한 반응 근거를 판단한다. 이 표는 기존 저장 결과를 전사한 것으로 coefficients·variance·covariance를 다시 추정하지 않았다.

### 원표 처리와 벌점의 36개 설정

원표 불일치의 영향을 살피는 세 가지 반응 처리는 출판 PT 유지, 인쇄 R×1,000 사용, S05·S27 제외 후 나머지 PT 유지다. 원문 Table 3에서 S05의 R=0.645·PT=510, S27의 R=0.510·PT=645를 확인했고, 어느 열을 정답으로 확정하여 덮어쓰지 않았다. 여기에 S40 포함/제외와 α=0, 0.01, 0.1, 1, 10, 100을 조합한 기존 36개 설정을 보충표에 전사하였다. α=0은 벌점 없는 최소제곱 설정이다.

S40의 R 공란은 기존 코드에서 원저자의 PT=1,000 정의에 따라 R=1로 처리한다. S40 제외는 적합 행의 제외이며 potency 기준을 다시 정규화하지 않는다. 출판 PT와 R×1,000 설정의 n은 S40 포함 시 40, 제외 시 39이고, S05·S27 제외 설정은 각각 38·37이다. 기존 계산에서는 각 설정의 적합 자료로 함량 평균·표본 SD, coefficients와 sample covariance를 구했으며, 표의 coefficients는 원래 mg/g 함량 단위에 대응한다. 후보 항과 전체 21쌍 합의 단위는 (U/µg)²다. 설정 간에는 coefficients도 달라지므로, 한 모형의 coefficients를 고정하고 covariance 항의 포함 여부만 비교한 Figure 4b와 구별한다.

Figure 4의 출판 PT·S40 포함·α=1은 기존 분석에서 사용한 대표 설정으로 유지하였다. 36개 결과의 후보 항 부호와 절댓값 범위를 별도로 제시하여 방향 유지와 크기 의존성을 구별하였다. 이 범위는 설정 간 최소·최댓값이며 신뢰구간·재표집 구간과 구별한다. 이번 표 작성에서는 기존 sensitivity_models.csv의 모든 행을 전사했으며 모형을 다시 적합하거나 α를 새로 선택하지 않았다.

### 단일·두 batch 제외의 820개 결과

특정 한두 batch에 후보 항이 의존하는지 살피기 위해, 전체 40개 batch에서 한 행을 제외한 40개 구성과 두 행을 제외한 780개 구성의 기존 결과를 사용하였다. 각 구성은 원표의 출판 PT와 7종 성분·α=1을 유지한 모형이며, 남은 batch 수는 각각 39·38이다. S40·S05·S27도 다른 batch와 같이 가능한 모든 제외 구성에 포함되며, 이를 제거할 때 남은 PT를 R로 바꾸거나 기준 potency를 재정규화하지 않았다.

기존 exclusions 함수는 각 구성의 남은 자료에서 성분별 평균·표본 SD와 regression coefficients를 구하고, 같은 남은 자료의 sample covariance로 후보 항 2βAβB Cov(cA,cB)를 계산하였다. 각 구성에서 coefficients와 covariance가 함께 바뀌므로, coefficients를 고정한 Figure 4b의 covariance 포함/제외 계산과 구별한다. 후보 성분쌍은 forsythoside A–isochlorogenic acid B로 고정했으며 각 제외 구성에서 다른 후보를 다시 고른 결과가 아니다.

이번에는 기존 leave_one_or_two_batches_out.csv의 820행 전체에서 후보 항의 음수·0·양수 개수, 절댓값의 최소·최댓값 및 그 제외 batch를 요약하였다. 요약·극값 표와 820행 전체 표를 연결하며 계수·covariance·후보 항의 원래 정밀도는 CSV에 유지한다. 제외 구성 간 범위는 신뢰구간과 구별하며, 같은 batch를 공유하는 820개 구성을 독립 반복으로 세지 않았다. 기존 적합·variance 계산을 다시 실행하지 않았다.

### batch 재표집

관측된 batch의 구성 비중이 달라질 때 고정 후보 항의 부호·크기가 어떻게 바뀌는지 기존 행 단위 bootstrap으로 살폈다. S40 포함은 원래 40개 행에서 40개를, 제외는 39개 행에서 39개를 복원 추출하며, 각 행의 7종 성분 함량과 출판 PT를 함께 유지했다. 포함 조건에서도 복원 추출 결과에 따라 개별 재표집에 S40이 빠질 수 있다. 기존 코드는 난수 seed 20261002의 연속 stream에서 S40 포함 후 제외를 각각 10,000회 수행하였다. 각 재표집에서 함량 평균·표본 SD와 α=1의 7성분 모형을 다시 구하고, 재표집 자료의 sample covariance와 coefficients로 후보 항을 평가하였다.

이번에는 bootstrap_summary.json의 음수 비율과 2.5·50·97.5 백분위수를 보충표에 전사하였다. 이 비율은 10,000회 중 고정 후보 항이 음수가 된 빈도이며, 백분위 범위는 그 항의 재표집 분포를 요약한다. 음수 빈도를 모집단 후보 항이 음수일 확률로, 백분위 범위를 후보 선정을 보정한 신뢰구간으로 사용하지 않는다. 재표집은 batch가 반복되거나 여러 batch가 빠질 수 있으므로, 한두 batch 제외 820개 결과의 범위와 구별한다.

후보 쌍은 기존 자료와 결과를 확인한 뒤 선정한 forsythoside A–isochlorogenic acid B로 고정하였다. 기존 코드는 각 재표집에서 동일한 성분 인덱스 [2,5]와 α=1을 사용하며, 후보 쌍·벌점을 다시 탐색하지 않았다. 따라서 이 bootstrap은 고정한 후보의 표본 구성 의존성을 평가한다. 후보를 다시 고르는 절차는 아래의 별도 분리 평가에서 다루었다. 이 표 작성에서는 재표집·적합·부호 빈도·분위수 계산을 반복하지 않았다.

S40 제외는 적합·재표집에 사용하는 행을 제외한 처리이며 나머지 PT의 기준을 다시 정하지 않는다. 원논문에서 S40을 1,000 U/µg로 정한 상대 potency는 그대로 유지했고, 기준시료 S40의 공통 측정 오차를 별도로 추출하는 모형은 사용하지 않았다. 고정 후보의 표본 변동과 후보 선정 범위는 Discussion에 연결한다.

### 후보 선정과 평가 자료 분리

기존 후보와 결과를 알고 설계한 후속 분석에서, 새로운 분할 생성·모형 적합 전에 2026-11-01 10:59:13 KST에 선정·분할·평가 기준을 고정하였다. 주 입력은 같은 40개 batch의 7종 함량과 인쇄 PT이며 S05·S27은 임의 교정하지 않았다. 원표 S3·Table 3과 기존 전사 입력의 대조를 확인하였다. 고정 계획의 SHA-256은 `17bb58de409eea049feb7094f6d36166d2a9f9653e5d41f8f0528144e2f5b908`이다. 이 고정은 기존 결과를 보기 전의 사전등록과 구별한다.

S01–S40의 번호를 정렬하고 PCG64(seed=20261101)로 20/20 분할을 생성하였다. 각 절반 안의 번호를 정렬한 뒤 순서가 작은 절반을 먼저 두어 비순서 분할의 중복을 배제하였다. 서로 다른 1,000개 분할에서 학습·평가 역할을 바꾸어 2,000회를 평가하였다. 모든 batch는 학습과 평가에 각각 1,000회 사용되며 함량과 PT는 같은 행으로 이동하였다. 분할 생성에는 함량·반응을 사용하지 않았다.

분할 $r$의 학습·평가 batch 집합을 각각 $\mathcal L_r,\mathcal E_r$로 두었다. 학습 집합에서 성분별 평균·표본 SD와 절편 및 7종 성분 ridge 모형의 coefficients $\widehat\beta_{j,r}$를 추정하였다. 벌점은 $\alpha=1$로 고정하고 추가 탐색을 하지 않았다. 성분 $j,k$의 함량을 $c_j,c_k$라 하면 학습 항은

$$
T^{\mathcal L}_{jk,r}
=2\widehat\beta_{j,r}\widehat\beta_{k,r}
\widehat{\operatorname{Cov}}_{\mathcal L_r}(c_j,c_k)
$$

이다. 모든 $j<k$의 21쌍 중 엄격히 음수인 항의 최솟값을 후보로 선정하였다. 정확한 동률은 원표의 성분 열 순서에서 $j$, 그다음 $k$ 순으로 처리하고 음수인 항이 없으면 후보 없음으로 남겼다. 평가 집합을 후보 선정이나 표준화·모형 적합에 사용하지 않았다.

선정 쌍과 학습 coefficients를 고정한 평가 항은

$$
T^{\mathcal E}_{jk,r}
=2\widehat\beta_{j,r}\widehat\beta_{k,r}
\widehat{\operatorname{Cov}}_{\mathcal E_r}(c_j,c_k)
$$

로 계산하였다. 학습·평가 covariance의 분모는 각각 해당 집합의 batch 수에서 1을 뺀 값이다. 항의 단위는 (U/µg)²다. 평가 항이 음수이면 해당 학습 모형 아래 두 성분 기여 합의 variance가 두 대각 항의 합보다 작다. 크기를 나타내는 비는

$$
\frac{\widehat{\operatorname{Var}}_{\mathcal E_r}
(\widehat\beta_{j,r}c_j+\widehat\beta_{k,r}c_k)}
{\widehat\beta_{j,r}^{\,2}\widehat{\operatorname{Var}}_{\mathcal E_r}(c_j)
+\widehat\beta_{k,r}^{\,2}\widehat{\operatorname{Var}}_{\mathcal E_r}(c_k)}
$$

로 정의하였다. 분모가 0이면 비를 계산하지 않는다. 분모는 같은 coefficients·성분별 variance에서 covariance를 0으로 둔 모형 계산 기준이다. 이 비는 실제 A 대 A+B의 variance 비가 아니다. 평가 반응 PT는 이 항의 계산에 들어가지 않으므로, 음의 항의 유지는 평가 자료에서 성분별 효과 기울기를 독립적으로 확인한 결과와 구별한다.

기존 forsythoside A–isochlorogenic acid B는 선정 여부와 관계없이 같은 학습 모형에서 고정한 참고 비교로 평가하였다. 이 후보의 전체 고정 평가, 그 후보가 선정된 분할에 한정한 평가, 매번 선정된 후보의 평가를 따로 요약하였다. 기존 후보 자체는 전체 자료를 확인한 뒤 정해졌으므로 고정 후보의 빈도를 후보 선정을 교정한 확률로 해석하지 않았다.

평가 자료의 전체 21쌍 합과 7종 predicted variance를 계산하고, 실측 PT의 variance를 prediction·residual·둘의 covariance 항을 포함한 항등식으로 대조하였다. 평가 prediction은 학습 반응 평균과 학습 함량 평균·coefficients로 구했다. 오차 비교는 모든 평가의 모형 오차제곱합을 학습 반응 평균만 사용하는 기준 오차제곱합과 비교한 $Q^2=1-\mathrm{SSE}_{\rm model}/\mathrm{SSE}_{\rm mean}$으로 정의하였다. RMSE는 모든 평가 오차제곱합을 평가 batch 수의 합으로 나눈 뒤 제곱근을 취했다. 같은 batch가 반복 평가에 포함되며 독립 표본 수를 늘리지 않는다. 주 조건의 학습 수는 20개로, 아래의 39개 학습 batch LOO와 다른 설계다.

S40 민감도 조건은 새 분할을 생성하지 않고 주 조건의 같은 배정에서 S40이 있는 쪽의 행만 제거하였다. 학습/평가 수는 19/20 또는 20/19이며 원래 S40이 평가 쪽에 있었는지에 따른 결과도 저장하였다. 나머지 PT의 원래 기준은 유지하므로 S40 공통 측정 오차를 제거한 분석으로 해석하지 않는다.

빈도·중앙값·2.5–97.5 백분위는 현재 40개 batch의 분할 분포를 요약한다. 후보 없음은 별도 건수로 남기고 선정 후보의 평가 요약은 후보가 존재한 분할을 분모로 한다. 모든 21쌍의 후보별 결과와 방향 반전도 제시하며 유리한 분할만 고르지 않았다. 신뢰구간·p-value·모집단 후보 확률을 계산하지 않았고, 이 새로운 국소 선정 규칙을 과거 문헌 탐색 전체의 오류 보정으로 사용하지 않았다. 선정과 평가 자료 분리의 일반 원칙은 [Varma와 Simon(2006)](https://doi.org/10.1186/1471-2105-7-91)의 Methods·Conclusion을 참고하였다. 해당 선례는 prediction error를 다루며 이번 covariance 항의 추론을 정당화하는 근거로 확대하지 않는다(전문 정독·출판본).

실제 계산은 selection.py의 train_select·assess_split·evaluate, 요약은 summarize.py에 대응한다. 기존 `model_audit.fit`만 재사용한 새 분리 평가였으며 기존 설정·제외·bootstrap·LOO를 재실행하지 않았다. 이번 원고 반영은 저장된 요약과 후보별 표의 전사다. 전수 검산과 전체 방법·코드·원문 대응을 연결하며 새 적합·모의를 실행하지 않았다.

### 개별 batch potency의 교차검증

후보 성분의 함량이 다른 다섯 성분의 정보에 더해 실제 potency의 prediction을 개선하는지 비교했다. 출판 PT와 전체 40개 batch(S40 포함)를 사용한 기존 LOO 결과다. 후보 성분을 제외한 다섯 성분은 chlorogenic acid, rutin, phillyrin, isochlorogenic acid C, caffeic acid이며, 여기에 forsythoside A만, isochlorogenic acid B만, 두 성분 모두를 포함한 네 모형을 구분했다. 각 모형에 α=0, 0.01, 0.1, 1, 10, 100을 적용한 기존 24개 요약 결과를 사용한다.

기존 코드에서는 batch i를 제외한 39개 batch만 fit에 전달하여 성분별 평균·표본 SD, 반응 평균과 regression coefficients를 구했다. 제외한 batch i의 성분 함량을 해당 학습 평균과 coefficients에 적용해 prediction을 얻었다. 평가 batch의 반응을 표준화·적합에 사용하지 않았다. 아래에서 $PT_i$는 출판 potency, $\widehat{PT}_{m,-i,\alpha}$는 모형 m·벌점 α에서 batch i를 제외하고 얻은 해당 batch의 prediction, $\overline{PT}_{-i}$는 학습 39개 batch의 평균이다.

$$
\mathrm{SSE}_m(\alpha)=\sum_{i=1}^{40}\left(PT_i-\widehat{PT}_{m,-i,\alpha}\right)^2,
\qquad
\mathrm{SSE}_{\mathrm{mean}}=\sum_{i=1}^{40}\left(PT_i-\overline{PT}_{-i}\right)^2.
$$

$$
Q^2_{m,\mathrm{mean}}=1-\frac{\mathrm{SSE}_m(\alpha)}{\mathrm{SSE}_{\mathrm{mean}}},
\qquad
Q^2_{m,5}=1-\frac{\mathrm{SSE}_m(\alpha)}{\mathrm{SSE}_5(\alpha)},
\qquad
\mathrm{RMSE}_m=\sqrt{\frac{\mathrm{SSE}_m(\alpha)}{40}}.
$$

$\mathrm{SSE}_5(\alpha)$는 같은 α·같은 학습/평가 분리의 나머지 5종 모형에 대한 오차제곱합이다. 평균 기준 Q²는 성분 함량 정보를 사용하는 전체 이득, 5종 기준 Q²는 후보 성분의 함량 정보를 포함했을 때 추가된 이득을 나타낸다. 두 비율은 오차제곱합의 상대 감소이고, 모형 적합 자료의 R²·실측 response variance 감소율·Figure 4d의 26개 차이에 대한 설명률과 구별한다. RMSE는 U/µg, SSE는 (U/µg)², Q²는 무차원이다.

모든 평가 batch에 대해 prediction을 한 번씩 얻어 총 40개 오차로 요약했고, 24개 모형 설정은 같은 40개 batch를 공유한다. 두 후보 성분은 기존 자료를 확인한 뒤 고정한 것이며 평가 fold 안에서 후보 탐색을 다시 수행하지 않았다. α=1을 기존 대표로 유지하고 여섯 α의 결과를 모두 제시한다. 이번 표 작성에서는 cross_validation_summary.csv를 전사하고 cross_validation_predictions.csv의 역할과 기존 코드를 대조했으며, 적합·prediction·오차 집계를 다시 실행하지 않았다. 대표 네 모형과 전체 24개 설정을 보충표에 제시한다.

Figure 4d에서는 비교할 두 batch를 함께 제외한 38개 batch로 각각의 PT를 predict한 뒤 두 prediction의 차이를 구했다. 따라서 개별 batch PT에 대한 LOO 지표와 batch 쌍의 PT 차이에 대한 대응을 서로 다른 평가로 기술한다.

### 실측 potency 차이와 모형 prediction 차이의 비교

40개 batch에서 가능한 780개 쌍을 만들고, 후보 두 성분 이외의 다섯 성분에 대해 각 batch 쌍의 함량 차이를 전체 40개 batch의 성분별 표본 표준편차로 나누었다. 다섯 표준화 차이의 제곱평균제곱근(RMS)이 0.5 이하인 26개 쌍을 Figure 4d의 비교 대상으로 삼았다. 그중 두 후보 성분의 함량이 서로 반대 방향으로 다르고 각각의 차이가 0.5 표준편차 이상인 8개 쌍을 구분하였다. 이 기준은 함량 분포를 확인한 뒤 정한 탐색 기준이며, 반응 차이로 비교 쌍을 고르거나 생물학적 동등성을 판정하기 위한 기준은 아니다.

Figure 4d의 x축은 두 비교 batch를 모두 제외한 38개 batch에서 평균·표본 SD와 7종 성분 ridge 모형(α=1)을 구한 뒤, 제외한 두 batch의 prediction을 뺀 값이다. y축은 원논문 Table 3의 두 출판 PT를 같은 순서로 뺀 값이다. 두 차이는 모두 입력표의 batch 번호순에서 뒤의 batch $j$ 값에서 앞의 batch $i$ 값을 뺐다. 점선 x=y에 가까울수록 해당 쌍에서 모형의 potency 차이가 실측 차이에 가깝다. 후보 두 성분 기여만의 차이와 전체 적합의 prediction 차이는 별도 저장 열이며 이 패널의 x축에 사용하지 않았다.

앞의 variance 분해는 전체 40개 batch에 동일한 coefficients를 적용한 결과인 반면, Figure 4d는 비교 쌍마다 두 batch를 제외해 적합한 결과다. 예를 들어 `all_780_observed_batch_contrasts.csv`의 S17–S24 행에서 held_pair_prediction_change는 −5.230292831 U/µg이고 observed_potency_change는 +243 U/µg다. 이 사례는 작은 모형 반응 차이와 큰 실측 차이가 함께 나타날 수 있음을 보여준다. 같은 batch가 여러 점에 재사용되므로 26개 비교를 독립 반복으로 세거나, 쌍별로 달라지는 모형의 차이를 모아 하나의 공통 적합 variance로 해석하지 않는다. 함량 유사성의 탐색 기준·후보 선정과 이 두 batch 제외 절차를 구분하며, 기존 대비표를 전사해 설명하고 새 적합·차이 계산을 실행하지 않았다.

## 261112 추가: 동일 분할에서 후보 성분쌍의 비교

현재 통합 원고 Figure 5·SM5에 해당한다. 기존 all_40 조건의 평가 2,000회에서 forsythoside A–isochlorogenic acid B, rutin–phillyrin, rutin–caffeic acid를 매번 같은 test batch에 대응시켰다. 원래 생성한 split과 fit을 유지하고 저장된 21쌍의 train/test 항을 모두 읽었다. 원표·보충 원표와 입력 해시를 대조했으며 새로운 split·fit은 생성하지 않았다. S40 제외 조건을 포함한 저장 84,000행은 누락·중복·합 검증에 사용했고, 주 비교는 S40를 포함한 all_40으로 고정했다.

교차항은 train에서 구한 coefficients $\hat\beta_i,\hat\beta_j$를 고정하여 test 함량 covariance에 적용한 $T_{ij}=2\hat\beta_i\hat\beta_j\operatorname{Cov}_{test}(c_i,c_j)$다. 정규화 분모는 같은 분할의 $D=\sum_i\hat\beta_i^2\operatorname{Var}_{test}(c_i)$다. 후보가 선정됐는지와 무관한 전체 음수 빈도·중앙값·분위수, T_ij/D를 요약하고, 같은 분할에서 후보 간 T의 차이를 구했다. 각 후보가 train에서 선정된 분할만의 조건부 결과도 구분했다. S40의 train/test 배정별 기술값과 covariance·coefficient 곱의 부호를 추가로 대조했다.

반복 분할의 빈도와 분위수는 동일 batch 40개에 대한 기술값이다. 독립 재현 횟수나 confidence interval로 사용하지 않았다. D에 대한 교차항의 비도 실제 A 대 A+B 반응 variance 감소율과 구분한다. 전체 21쌍의 합 및 기존 prediction 평가는 저장 결과를 그대로 참조했다.

실행 전 비교 기준, 전수 대조, 부호 대조, ST1 결과.
