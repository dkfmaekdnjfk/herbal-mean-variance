> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

- `PAIRS`: 고정된 7종 성분 순서에서 i<j인 21쌍. `pair_index`는 이 목록의 0 시작 번호이며 보고서에서는 실제 성분명을 쓴다.
- `fit`: 기존 `model_audit.py`에서 import한 표본 SD 표준화·절편·ridge 확장 최소제곱. α=1, 학습 자료로만 평균·SD·coefficients 추정. coefficients는 원 mg/g 단위로 환산된다.
- `partitions`: PCG64(20261101), 유일한 비순서 20/20 분할 1,000개. 작은 인덱스 절반을 먼저 두고 중복을 배제한다. 각 분할을 양방향으로 평가해 모든 batch가 학습·평가에 1,000회씩 포함된다.
- `train_select`: 학습 자료의 `2*beta_i*beta_j*Cov_train(i,j)` 최솟값이 엄격히 음수면 선정한다. 정확한 동률은 PAIRS 순서, 음수 없음은 후보 없음이다.
- `assess_split`: 선정한 쌍과 학습 coefficients를 유지하고 평가 자료의 함량 covariance에 대한 항을 계산한다. 평가 반응은 선정에 들어가지 않으며 prediction error·실측 variance에만 사용한다.
- `selected_test_pair_ratio`: 두 성분의 합 prediction variance를 두 대각 항의 합으로 나눈 비. 같은 coefficients·각 성분 variance에서 covariance=0인 계산 기준과 비교한다. 1 미만은 두 성분 모형 기여 사이 상쇄이며 처방 전체 또는 실제 본초 추가의 variance 감소가 아니다. 분모 0이면 미정으로 남긴다.
- `test_all_pair_sum`: 같은 학습 coefficients에서 평가 자료의 전체 21쌍 항의 합. `test_diagonal_sum + test_all_pair_sum = test_predicted_variance`.
- `test_prediction_residual_cross`: 평가 prediction과 실제 potency에서 뺀 residual 사이 covariance의 2배. 평가 자료에서는 0이라고 가정하지 않는다.
- `test_SSE`, `baseline_SSE`: 평가 반응과 전체 7종 모형 prediction 또는 학습 반응 평균 사이 오차제곱합. `prediction_Q2_vs_mean=1-sum(test_SSE)/sum(baseline_SSE)`, `prediction_RMSE=sqrt(sum(test_SSE)/sum(n_test))`. 반복 분할의 기술적 prediction 비교다.
- `fixed_*`: 각 학습 자료의 7종 모형에서 기존 후보 forsythoside A–isochlorogenic acid B만 고정해 계산한 비교. 선정 규칙에는 영향을 주지 않는다.
- `remove_S40_same_partitions`: 주 분할에서 S40이 있는 쪽에서만 그 행을 제거한다. 평가/학습 표본 수는 19/20 또는 20/19다. 원래 기준시료 S40의 공통 측정 오차를 제거하지 않는다.
- `S40_in_test_original_partition`: S40 제거 전 분할에서 평가 쪽에 S40이 있었는지. 대응 조건에서도 같은 값을 유지해 층화한다.
- `distribution`: 결측 제외 후 2.5·50·97.5 백분위. 신뢰구간이 아닌 같은 40개 batch의 분할 분포다.
- `describe`: 선정 존재·기존 후보 선택·음의 평가 항·전체 항·prediction 비교를 요약한다. 선정 후보 항의 빈도는 후보가 존재한 분할을 분모로 하고 후보 없음은 별도로 센다.
- `build`: 전체 후보 21쌍의 선정 건수와 후보별 평가 분포·두 S40 층·제거 전후 대응 차이를 저장한다.
- `analysis_metadata.json`: 실제 실행 시각·계획 해시·입력/출력/소스 해시·환경·새 적합 수. 검산·보고서 생성은 별도 기록이다.
