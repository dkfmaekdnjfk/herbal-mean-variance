> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

- `SOURCE`: Shi2013 공식 보충 DOC. 편집·변환하여 덮어쓰지 않는다.
- `BER`: berberine 농도 0·1·5·10·15·30 μM. Evodiamine은 0·45 μM다.
- `PHASES`: G0/G1, G2/M, S 단계의 세포 비율. 서로 독립인 반복 측정 3개가 아니다.
- `read_source`: DOC의 Table 1을 행 이름과 함께 추출하고 12개 농도 조합에 연결한다.
- `values_percent`: 한 사각형에서 (berberine 낮음, evodiamine 0), (높음, 0), (낮음, 45), (높음, 45) 순서의 값이다.
- `ber_change_evo0_pp`, `ber_change_evo45_pp`: evodiamine을 고정하고 berberine만 늘린 반응 차이(%p).
- `evo_change_ber_low_pp`, `evo_change_ber_high_pp`: berberine을 각 구간의 낮은·높은 농도로 고정하고 evodiamine을 0→45 μM로 늘린 반응 차이.
- `interaction_pp`: 다른 성분의 농도에 따라 개별 농도 변화의 영향이 얼마나 달라지는지 나타내는 차이의 차이. 분자적 기전을 뜻하지 않는다.
- `ber_only_from_start_pp`, `evo_only_from_start_pp`: 동일한 출발 조합에서 각 성분만 바꾼 차이.
- `joint_pp`: 두 성분을 모두 바꾼 두 처리군 사이의 실제 표 값 차이.
- `first_ber`, `first_evo`: 각각 berberine 또는 evodiamine을 먼저 바꾸는 중간 조합으로 차이를 나눈 결과. 처리군 간 비교이지 시간 경과 시험이 아니다.
- `both_orders_opposing`: 두 순서에서 모두 중간 조합까지의 변화와 이후 변화의 부호가 반대인 경우. 표본오차에 대한 부호 안정성을 뜻하지 않는다.
- `joint_smaller_than_both`: 두 단계가 반대 부호이며 남는 차이의 절댓값이 두 단계 각각의 크기보다 작은지 표시한다. 작은 차이의 생물학적 허용폭을 정한 값은 아니다.
- `HALF_LAST_DIGIT`: 인쇄값의 마지막 자리에서 생길 수 있는 반올림 오차 ±0.005 %p. 두 값 차이는 ±0.01, 차이의 차이는 ±0.02 %p 이내다. 반올림이 아닌 절삭이면 해당 범위는 적용되지 않는다.
- `finite_difference_pp_per_uM`: 반응 차이를 해당 성분 농도 차이로 나눈 값. 서로 다른 폭의 구간을 비교할 때 참고하며 연속적인 국소 감도로 해석하지 않는다.
- `summary`: 반응별·방향별 결과를 따로 집계한다. 비율 3종의 건수를 합하여 증거의 반복 수로 쓰지 않는다.
