> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 중요 함수와 변수

| 이름 | 뜻 |
|---|---|
| `SOURCE` | 원문 Table 3의 평균·SEM·n을 보존한 기존 후보 비교 전사 CSV |
| `rounding_half` | 인쇄된 소수 마지막 자리 반폭. 소수 자리 정보를 원래 표 문자열에서 보존한 경우에만 인쇄 반올림 범위를 뜻함 |
| `summary` | 원표 평균과 SEM, 군당 n을 재사용 함수가 요구하는 평균과 SD로 변환 |
| `compare` | 기존 독립군 표본 분산비·F 구간과 Welch 평균차 구간. `primary=False`로 과거 6개 비교의 동시구간 적용을 피함 |
| `C5`, `P2.5` | 각각 캐모마일 꽃 분획 5%, 석류 꽃 분획 2.5% 연고. 추가 후 연고에는 두 성분이 함께 존재 |
| `variance_ratio` | 추가군의 환산 SD² / 단독군의 환산 SD². 두 군 n이 6으로 같아 SEM 비의 제곱과 동일 |
| `mean_difference` | 추가군−단독군의 상처 수축률(%p) |
