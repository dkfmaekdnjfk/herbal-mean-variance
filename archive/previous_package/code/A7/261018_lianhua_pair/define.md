> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

`FEATURES`: S3의 원래 7종 성분 열 순서. `PAIR=(2,5)`: forsythoside A와 isochlorogenic acid B, 0부터 세는 Python 열 번호. `RESPONSE`: 논문 Table 3의 PT, U/µg 표기 그대로. `ORIGINAL`: 전체 보충 DOCX와 보존 논문 XML. `PREVIOUS`: 기존 독립 분석 결과. 새 경로를 선택하지 않으면 `DEFAULT`가 새 분석 결과 폴더다.

## 자료와 모형

`load_source`: S3를 DOCX XML에서, Table 3을 논문 XML에서 직접 읽고 40개 batch 번호·값·결측을 기존 CSV와 대조한다. `sha`: 파일의 SHA-256.

`fit`, `decomposition`: 기존 검증 모듈에서 import. 표본 SD로 표준화하고 ridge의 제곱합 목적함수에서 alpha=1을 사용한다. 표준화·평균은 각 적합 자료에서 다시 구한다. coefficients는 원 mg/g 단위로 환산된다.

`covariance_split`: 7종 성분의 mg/g 합을 중심화한 값에 각 중심화 성분값을 투영한다. `related`는 농도 합과 선형적으로 연결된 차이, `remaining`은 그 차이를 뺀 값이다. 새 coefficients를 추정하지 않고 원래 7종 모형의 coefficients를 유지한다. `pair_term=2*beta_A*beta_B*Cov(A,B)`, 단위 (U/µg)². covariance는 분모 n−1이다.

`scenario_models`: PT·R×1000·S05/S27 제외, S40 포함·제외, alpha 0·.01·.1·1·10·100의 36조건. S40의 R 결측에 1을 사용하는 처리는 S40=1000이라는 원문 정의를 그대로 적용한다. 반응값을 임의 교정하지 않는다.

`exclusions`: 한 batch씩 제외한 40조건과 두 batch씩 제외한 780조건. 각 조건에서 평균·SD·모형·covariance를 다시 계산한다. 두 batch를 함께 제외한 모형으로 제외 batch의 potency도 계산한다.

## 관측 비교·검증·재표집

`observed_contrasts`: i보다 j의 값이 얼마나 다른지 계산한다. `delta_A/B`는 mg/g, `contribution_A/B`는 기존 coefficient를 곱한 potency prediction 변화, `observed_potency_change`는 실제 출판 potency 차이다. `other5_standardized_RMS`는 나머지 5종 성분의 표준화 차이 제곱의 평균에 제곱근을 취한 거리다. 40개 batch의 표본 SD를 사용한다. `cancellation_fraction`은 성분쌍 prediction 변화의 보완 정도이지 실측 variance 감소율이 아니다. `.5` 거리와 각 후보 성분 `.5 SD`는 생물학적 동등성 기준이 아닌 탐색용 비교 조건이다.

`cross_validation`: 나머지 5종, 5종+A, 5종+B, 7종의 4개 모형×6개 alpha×40 LOO. `Q2_vs_mean=1−SSE_model/SSE_training_mean`, `Q2_vs_other5=1−SSE_model/SSE_other5`이다. 양수면 해당 기준보다 제외 batch의 오차제곱합이 작다. 같은 비교 자료를 공유하므로 독립 검증 24회로 세지 않는다.

`run_bootstrap`: 난수 seed 20261002의 연속 stream에서 S40 포함 후 제외를 각각 10,000회 수행한다. batch 행을 함량·반응 함께 복원 추출한다. `sign_combination`은 covariance와 coefficient 곱의 공동 부호다. `difference_nonnegative_minus_negative`는 음의 항이 아닌 재표집과 음의 항인 재표집에서 해당 batch의 평균 출현 횟수 차이다. batch의 인과적 영향이나 확률 검정이 아니다. `bootstrap_draw_indices.npz`는 원본 행 순서에 대응하는 0 시작 인덱스다.

`main_analysis`: 신규 분석의 출력 전체를 기록한다. `run_analysis.main`: 이미 존재하는 출력은 덮어쓰지 않고, 계산 뒤 독립 SVD로 주모형 coefficients와 quadratic variance를 대조한다. `analysis_metadata.json`은 이번 실제 실행 범위와 입력·코드 해시를 기록한다.

## 보고서 생성

`inline_math`: 본문에 쓰는 기호를 MathML로 표시한다. `appendix`: AST에서 실제 함수·클래스의 행 범위를 읽어 코드 대응표를 만든다. 공통 `model_audit.py`에서는 사용한 `fit`·`decomposition`만 기록한다. `build_report`: 저장 CSV와 PNG에서 HTML을 만들고 표·그림·수식 참조에 내부 링크를 붙인다. `report_revision_date`는 문서 개정일이며 `analysis_execution_date`와 구별한다. 보고서 생성은 새 분석 실행을 뜻하지 않는다.

`sidebar`: 본문 h2·h3의 제목·순서·앵커를 읽어 대절·소절 목차를 생성한다. `SCRIPT`: 좁은 화면의 목차 펼침 상태, 현재 절 표시, 닫힌 부록의 링크 이동과 인쇄 시 부록 표시를 처리한다. 본문은 문서 스크롤을 유지하며 목차 목록만 별도로 스크롤한다.
