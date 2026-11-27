> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수·변수 정의

## source.py
- `ROOT`, `TRANS`, `SRC`, `XML`, `DOCX`: 프로젝트·기존 전사표·정식 원문과 보충표 경로. 입력은 읽기만 한다.
- `DEFAULT_OUT`, `REPORT`: 이번 분석 결과 폴더와 HTML.
- `ORDER`, `SAMPLES`: 모든 11개 지표, S1–S9. 통계적 결과에 따라 제외하지 않는다.
- `UP`: 원논문에서 증가를 유리하게 평가한 PT·APTT·RCEI.
- `load()`: Table S1 143개 셀 및 Table 1 9개 배합을 기존 전사표와 대조한다. Table 4는 방향 대조에만 사용한다.
- `old_parser()`: 기존 DOCX·JATS 표 파서를 재사용한다.

## analysis.py
- `moments_table()`: mean, SD², 개별 95% 구간, `benefit`과 `closeness`를 만든다.
- `benefit`: 원문의 방향 × (배합 평균 − 혈액 정체 Model군 평균). 증가 방향은 +1, 감소 방향은 −1.
- `closeness`: −|배합 평균 − 정상군 평균|. 평균 평가 기준의 민감도이며 개별 동물의 절대편차 평균이 아니다.
- `envelope()`: 모든 λ≥0에서 `a−λv`가 최대인 배합과 구간을 부등식으로 푼다. 경계 동률은 양쪽 구간에 포함한다.
- `probes()`: λ=0, 관측 최적 구간 내부, variance만의 선택. 내부값은 임상 선호의 추정치가 아니다.
- `uncertainty()`: 독립 정규 집단의 표본평균과 표본variance의 분포로 50,000회 모의 추출한다. 선택 빈도와 평균만의 선택 대비 각 후보의 Welch 평균차 구간·F variance비 구간을 반환한다.
- `selection_frequency`: 가정한 분포에서 재추출했을 때 최대 점수를 갖는 빈도. 최적일 사후확률로 해석하지 않는다.
- `lambda_low/high`: 지표 단위의 역수. 다른 지표의 λ와 수치로 비교하거나 합치지 않는다.

## 실행·표현·검증
- `run_analysis.main()`: 전체 계산, CSV 및 입력·코드 hash manifest 저장.
- `figures.make()`: Figure 1 전체 평균·variance, Figure 2 선택 순서, Figure 3 추정 불확실성. 각 지표 별도 계산.
- `make_report.main()`: 저장된 계산 결과·원문 근거로 보고서 생성. 통계 계산은 수행하지 않는다.
- `report_tables.py`: HTML 표·링크·MathML 렌더링. 숫자는 결과 CSV에서 가져온다.
- `verify.main()`: 원표 전사 대조, 99개 SD²·구간, 22개 선택 문제의 λ 전역·경계, 선택 빈도 합계, 보고서 내부·외부 파일 링크 확인. Table 4와 Table S1의 변환 대응도 별도 기록한다.

## audit_aptt.py
- `main()`: APTT 9개 행의 정규화 대조·반올림 범위·조건부 선택을 계산하고 별도 aptt_audit/에 기록한다.
- `d_low`, `d_high`: S7을 제외한 8개 행의 인쇄 정밀도를 만족하는 공통 정규화 분모의 필요 범위. 통계적 신뢰구간이 아니다.
- `implied`: 다른 8개 인쇄 평균과 Table 4의 S7 정규화값을 고정했을 때 역산한 S7 평균. 원측정값의 추정치나 정정값으로 사용하지 않는다.
- `conditional`: S7 평균만 달리한 가정적 입력 사본. 원래 SD와 나머지 142개 셀은 그대로다.
- `conditional_choices.csv`: 4개 입력 조건·2개 평균 평가 방식별 APTT 선택 구간.
- `conditional_counts.csv`: 각 입력 조건에서 선택이 바뀌는 지표 수. 기존 main 결과를 대체하지 않는다.
