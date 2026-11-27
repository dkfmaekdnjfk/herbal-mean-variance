> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Berberine–evodiamine의 반대 농도 변화

한 성분을 늘리고 다른 성분을 줄였을 때 반응 차이가 작은 이유를, 각 성분만 바꾼 실측 반응과 비교한다. Chen2022의 본문 Table 2–7에서 명시된 평균·SD를 직접 읽는다. 그래프의 위치·색상을 환산하지 않고 개별 반복값도 생성하지 않는다.

```sh
/opt/homebrew/bin/python3 code/scripts/261020_berberine_evodiamine/run_berberine_evodiamine.py
```

Python numpy·scipy와 시스템 `pdftotext`를 사용한다. 입력은 `obsidian/99_Assets/papers/261020_independent_pair_tables/Chen2022_BerberineEvodiamine.pdf`다. 출력은 `results/final/261020_berberine_evodiamine/`의 JSON 4개다. 기존 출력이 있으면 중단하며 재실행은 새 `--output` 경로를 지정한다.

- 주 분석은 Table 2의 24시간 cell viability다. Table 3–5는 반응 종류별 보조 결과이며 Table 6–7의 단백질 비율과 합산하지 않는다.
- 각 군에 독립 관측 3개가 있다는 조건 아래 Welch 근사 95% 구간을 계산한다. n=3의 실제 독립성은 출판 방법만으로 확정하지 못했다. 특히 Table 3–5의 방법은 관찰 시야 3개를 설명한다.
- 동일한 출발 조건에서 각 성분만 바꾼 변화의 합과 실제 동시 변화가 다른지 평가한다. 경유 순서에 따른 정확한 차이의 합은 별도로 확인하며 상쇄 기전의 검정으로 취급하지 않는다.
- 모든 128개 대비를 출력한다. 주 분석 16개와 나머지 112개는 각각 별도의 탐색적 family로 Bonferroni 구간도 제공한다. 구간을 근거로 동등성이나 분자적 synergy를 확정하지 않는다.
- 군 평균 사이 covariance가 알려지지 않은 영향을 SE 수준에서 비교한다. 가정한 correlation에 Welch 자유도를 임의로 적용하지 않는다.

구현 참고: `261018_hq_hl_response/analysis.py`의 가중치 대비와 Welch 근사. 기존 본체인 약재 투여량 연결·사각형 열거·CSV 대조는 사용하지 않는다. 이번 본체는 PDF 표 추출, 반대 농도 변화의 공통 출발점 비교와 미확인 covariance의 SE 민감도다.
