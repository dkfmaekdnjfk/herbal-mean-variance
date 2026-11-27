> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

- `DOSES`: berberine·evodiamine 농도(μM)의 순서. (0,0), (30,0), (0,0.8), (30,0.8).
- `source_tables`: PDF 본문의 Table 2–7에 명시된 평균·SD 64쌍을 추출한다. 위첨자 유의성 표식을 제거하되 숫자 자체는 바꾸지 않는다. 원문 n=3을 보존하고 실제 반복 구조는 별도 기록한다.
- `WEIGHTS`: 동일한 반응의 4개 군 평균에 적용하는 대비 가중치다. 다른 단위·세포주의 결과는 합치지 않는다.
- `berberine_up_evodiamine_down`: (0,0.8)에서 (30,0)으로 바꾼 두 조건의 평균 차이.
- `sum_of_separate_changes_from_evodiamine_only`: (0,0.8)에서 berberine만 늘린 변화와 evodiamine만 줄인 변화의 합. 실제 두 성분 동시 변화와 같다고 가정하지 않는다.
- `interaction`: (30,0.8)−(30,0)−(0,0.8)+(0,0). 다른 성분의 농도에 따라 개별 농도 변화의 영향이 달라지는 정도이며 분자적 작용 기전이나 정규화된 synergy 점수가 아니다.
- `contrast`: 공유하는 군을 가중치 단계에서 합친 뒤 SE·Welch 자유도·95% 구간과 Bonferroni 구간을 계산한다. 원문 SD를 SE로 오인하지 않는다.
- `se_psd_bounds`: 주어진 군별 SE와 양의 준정부호 covariance 행렬이라는 조건만으로 가능한 대비 SE의 최소·최대. confidence interval이 아니다.
- `assumed_rho`: 군 평균의 correlation을 모두 같은 값으로 놓은 감도 점검의 가정값. −1/3, 0, 0.5, 1을 사용한다. 원자료에서 추정한 값이 아니다.
- `mean_rounding_bound`: 원문에 인쇄된 평균의 마지막 자리에서 생기는 대비의 최대 반올림 오차. SD의 불확실성이나 표본오차와 구별한다.
- `analyze`: 세포주·반응 지표 조합 16개 각각의 대비 8개, covariance 민감도, 차이 합의 항등식과 SciPy 두 군 검산을 수행한다. 반응 지표 8종을 세포주 2종에서 구별한 결과이며 독립 반복 16개가 아니다.
