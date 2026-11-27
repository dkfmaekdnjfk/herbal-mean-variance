> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 복방혈전통 배합의 평균·variance와 선택

목적: Liu2014의 실제 9개 배합에서 평균만 평가한 선택과 variance도 평가한 선택이 달라지는지 H5를 검토한다. 기존 성분쌍 regression은 재실행하지 않는다. 원자료와 전사표는 수정하지 않는다.

## 사전 설계와 범위

- 입력: `results/final/261001c_herb_pair_analysis/transcribed/cxc_outcomes_all.csv` 및 `cxc_herb_design.csv`. 13개 군×11개 지표 전체를 읽고 원문 보충 Table S1의 143개 셀과 대조한다. 선택 대상은 S1–S9의 99개 값이다. 대조군은 지표 해석에 사용한다.
- 방향: 원문 Methods 7–8, Results 3, Table 4와 대조한다. WBV 다섯 shear rate·PV·MPAR·EAI 감소, PT·APTT·RCEI 증가. 단위와 지표는 합산하지 않는다.
- 주 분석: 지표별 개선량 = 방향×(배합 평균−모형군 평균), variance = SD². U = 개선량 − λ variance, λ≥0. 9개의 직선이 가장 큰 값을 갖는 모든 λ 구간을 부등식으로 계산한다. λ는 해당 지표 단위의 역수이며 추정된 임상 선호가 아니다.
- 평균 평가 민감도: 정상군 평균과 배합 평균의 절대 차이가 작을수록 유리한 평가를 별도로 적용한다. 정상군 평균은 임상 목표치가 아닌 실험 내 참고값이다.
- 불확실성: 각 평균의 t 구간과 각 variance의 chi-square 구간(개별 95%, 정규·독립 동물 가정). 별도로 정규 plug-in parametric bootstrap 50,000회에서 군별 평균과 SD²를 함께 변동시켜 선택 빈도를 확인한다. 지표 간 상관은 미확보이므로 지표별로 계산한다. 모의 선택 빈도는 참 최적 배합의 사후확률이 아니다.
- 보고: 관측 선택 구간·평균 손실·variance 감소를 먼저 제시하고 추정 불확실성을 함께 해석한다. 유의성으로 계산 가능한 결과 제시를 막지 않는다. 모든 지표와 배합을 보존한다. 신규 p-value 검정이나 지표 통합은 하지 않는다.

## 실행

프로젝트 루트에서 `python3 code/scripts/261025_cxc_mean_variance/run_analysis.py`.
기본 결과: `results/final/261025_cxc_mean_variance/`. 이미 있으면 중단한다. 재생성은 `--out /새/결과/폴더`로 한다. `--force`는 자신이 만든 기존 결과를 재생성할 때만 쓴다.
`python3 code/scripts/261025_cxc_mean_variance/make_report.py`는 저장된 계산 결과에서 HTML을 만든다.
그림 생성은 `python3 code/scripts/261025_cxc_mean_variance/figures.py`, 검산은 `python3 code/scripts/261025_cxc_mean_variance/verify.py`로 실행한다. 검산을 먼저 한 번 실행해 원표 변환 대조표를 만들고, HTML 생성 후 다시 실행해 링크를 확인한다.

## 모듈

- `source.py`: 지표 정의, 원표·전사표 대조, 9개 배합 입력.
- `analysis.py`: 평균·variance 구간, 선택 구간, 불확실성 계산.
- `figures.py`: 11개 지표의 원단위 평균·variance 및 선택 빈도. `_figstyle.py` 재사용.
- `run_analysis.py`: 계산 실행·출력·manifest.
- `make_report.py`: 저장 수치와 원문 근거를 HTML로 연결.
- `report_tables.py`: 결과 표·링크·MathML 표시.
- `verify.py`: 전 행·선택 구간·그림 입력·링크 독립 검산.

계산 로직은 기존 성분쌍 분석과 다르므로 신규 작성한다. 원표 파서는 기존 `261001c_herb_pair_analysis/data.py`의 함수를 import하여 재사용하고, 통계·수치 검산은 별도 구현한다. Figure는 가로축 원반응 평균, 세로축 동물 간 variance, 점 하나 배합 하나, 색은 평균만의 선택과 variance를 포함해 선택되는 배합을 구별한다. 정상군 평균을 수직선으로 표시한다.

## APTT 원표 불일치 확인 (2026-10-26)

`python3 code/scripts/261025_cxc_mean_variance/audit_aptt.py`는 보존한 Table S1·Table 4의 APTT 열을 대조한다. 평균 소수 둘째 자리·정규화값 소수 넷째 자리의 반올림 범위를 고려하고, 다른 8개 평균을 고정해 S7 평균을 역산한다. `analysis.moments_table()`·`all_envelopes()`를 재사용하여 S7 평균만 14.01·14.02·역산값으로 가정한 선택을 계산한다. SD=1.37 고정은 민감도 비교의 가정이다. 새 측정값으로 등록하거나 기존 입력·주 분석·bootstrap을 덮어쓰지 않는다.

출력은 `results/final/261025_cxc_mean_variance/aptt_audit/`의 normalization·conditional_choices·conditional_counts CSV와 audit.json이다. publisher_check.json과 HTML·Table 4 PNG는 2026-10-26 공식 사이트 재조회 기록이다. 재다운로드한 DOCX는 보존 원본과 SHA-256이 같아 사본을 영구 보존하지 않았다. 코드 재실행은 온라인 조회를 하지 않으며 이 확인 시각을 갱신하지 않는다. 자세한 판정은 EXP 261026c와 보고서 §2.3에 있다.
