> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 연화청온 후보 선정과 평가 자료 분리

40개 batch의 성분 함량·COX-2 억제 potency로 학습 자료에서 고른 성분쌍이 평가 자료에서도 음의 기여를 보이는지 평가한다. 기존 후보·결과를 알고 설계한 후속 분석이다. 선정·분할·평가 기준은 새 자료 분할·적합 전에 `analysis_plan.json`과 SHA-256으로 고정했다. 실제 본초 추가 실험과 구별한다.

## 실행과 보존

프로젝트 루트에서 NumPy·pandas·lxml을 사용할 수 있는 Python 3.12로 실행한다. 기존 환경을 사용하며 패키지를 설치하지 않는다.

```sh
python3 code/scripts/261101_lianhua_selection/run_analysis.py
python3 -m unittest discover -s code/scripts/261101_lianhua_selection -p 'test_*.py'
python3 code/scripts/261101_lianhua_selection/verify.py
python3 code/scripts/261101_lianhua_selection/report.py
```

다른 경로에서 재현할 때는 분석·검산·보고서의 세 명령 모두에 동일한 `--output results/runs/2611/lianhua_selection_reproduction`을 붙인다. 아직 존재하지 않는 프로젝트 내부 폴더를 지정한다.

기본 출력은 `results/final/261101_lianhua_selection/`. 기존 출력 폴더가 있으면 분석은 중단한다. 검산과 보고서 생성은 저장 결과를 읽으며 새 적합을 수행하지 않는다. 보고서와 검산의 `--output`은 같은 기존 결과 폴더를 지정한다. 이전 `261018_lianhua_pair` 실행기·설정 분석·제외 분석·bootstrap·LOO는 호출하지 않는다.

## 구조와 실제 재사용

- `selection.py`: batch 분할, 학습 내부 선정, 고정 coefficients의 평가 자료 분해. 기존 `261006_candidate_verification/model_audit.py:fit`을 그대로 import한다.
- `run_analysis.py`: 계획·입력 해시 확인, 기존 `261018_lianhua_pair/sources.py:load_source`를 통한 원표 대조, 새 분석 실행과 전체 결과 저장.
- `summarize.py`: 선정 후보·분할·S40별 기술 요약. 빈도와 분위수는 독립 반복의 추론이 아니다.
- `verify.py`: 저장된 coefficients·분할·원입력으로 선정, prediction, variance 항등식을 전수 검산한다. 별도 최소제곱 비교는 정해 둔 분할의 구현 검산에 한정한다.
- `test_selection.py`: 학습·평가 정보 분리와 후보 없음·상보 분할의 의미 있는 검사.
- `report.py`: 기존 `261018_lianhua_pair/report_tools.py`의 스타일·표·수식·링크와 `report_navigation.py`의 목차를 import하여 HTML·읽기용 Markdown을 생성한다. 수치 계산은 다시 실행하지 않는다.

새 핵심 로직은 기존 고정 후보 bootstrap·LOO와 달라 실행기를 복사하지 않았다. 검증된 적합·원표 파서·보고서 표현은 import로 재사용한다. 함수·변수·해석은 `define.md`, 계획 시점과 입력·소스 해시는 실행 결과의 metadata에 기록한다.

## 자료와 해석

공식 보충 S3 280개 함량과 본문 Table 3의 40개 PT를 전사 입력과 대조한다. S05·S27은 인쇄 PT를 유지하고 S40=1000 U/µg를 유지한다. 1,000개 20/20 상보 분할의 양방향 2,000회에 S40 제거 대응 조건을 추가한다. 이는 같은 자료에서 총 4,000개 새 적합이며 새로운 독립 batch 4,000개가 아니다. 기존 결과를 새로 재현하는 실행과 구별한다.

성분쌍 항은 학습 coefficients와 평가 함량 covariance가 결합한 모형상 기여다. 쌍의 합 variance와 covariance를 0으로 놓은 비교의 비율은 동일 본초량 추가 전후의 variance 비가 아니다. 전체 21쌍 합·실측 potency·prediction error를 함께 제시한다. p-value·신뢰구간·인과적 기전 확증을 생성하지 않는다.
