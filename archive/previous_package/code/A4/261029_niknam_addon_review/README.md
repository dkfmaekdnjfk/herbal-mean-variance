> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Niknam2021 상처 수축률의 본초 추가 비교

기존 원표 전사 `obsidian/99_Assets/source_audits/261029_reviewed_case_tables/all_comparisons.csv`의 Niknam 8행을 불러, 같은 연고 농도의 캐모마일 5% 또는 석류꽃 2.5% 기준 두 방향과 각 4개 시점을 비교한다. 군당 n=6, 원표 값은 평균±SEM이다. 통상 SEM=SD/√6으로 SD를 환산한 뒤 기존 `261023_hq_hl_variance/comparison.py`의 분산비와 평균 차이 구간 계산을 재사용한다.

실행: `python3 code/scripts/261029_niknam_addon_review/run_analysis.py`

출력: `results/final/261029_niknam_addon_review/wound_8_comparisons.csv`와 `metadata.json`. 개별 F 및 Welch 95% 구간은 독립 정규군·표준 SEM의 가정 아래 사후 계산했으며 다중 비교를 보정하지 않았다. 반복 시점과 비교는 군을 공유한다. 기존 성분의 연고 농도는 같지만 실제 도포량은 원문에 기재되지 않았다.
