> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 연화청온캡슐 후보 성분쌍의 심층 분석

기존 40개 batch의 forsythoside A–isochlorogenic acid B를 대상으로, 음의 성분쌍 항이 나타나는 조성·표본 조건과 실제 COX-2 potency의 대응을 평가한다. 질문과 선택 기준은 `analysis_plan.json`, 함수·변수는 `define.md`에 기록한다. 후보와 기존 결과를 알고 시작한 후속 분석이다.

새 핵심 계산은 기존의 90조건 탐색과 다르므로 기존 실행 파일을 복사하지 않았다. 기존 `261006_candidate_verification/model_audit.py`의 `fit`과 `decomposition`은 그대로 import한다. 원본 S3 DOCX와 본문 Table 3 XML을 새로 읽고 기존 입력과 대조한다. 기존 bootstrap 요약을 동일 seed·순서로 재현하되 각 재표집의 성분쌍 항·covariance·coefficients·표본 구성도 저장한다. 그림 스타일은 `_figstyle.py`를 공유한다.

## 실행

프로젝트 루트에서 계산한다. NumPy·pandas·lxml은 묶음 Python, 그림은 matplotlib이 설치된 기존 Homebrew Python을 사용한다. 새 패키지는 설치하지 않는다.

```sh
<local-path-omitted> code/scripts/261018_lianhua_pair/run_analysis.py
/opt/homebrew/bin/python3 code/scripts/261018_lianhua_pair/figures.py
<local-path-omitted> code/scripts/261018_lianhua_pair/run_analysis.py --report-only
```

계산 출력이 있으면 중단한다. `--output`으로 다른 폴더를 지정하여 재실행할 수 있다. 그림에도 같은 `--output`을 적용하고 보고서만 생성할 때는 `--report-only --output`으로 해당 결과를 지정한다. 새 출력 폴더의 HTML은 그 폴더에 생성된다.

## 모듈과 산출물

- `sources.py`: 전체 S3 280개 성분값과 Table 3을 직접 읽어 기존 입력과 비교한다. 원본은 읽기만 한다.
- `analysis.py`: 36개 반응·기준·regularization 조건, coefficients를 고정한 농도 합 관련 covariance 분해, 40개 단일·780개 이중 batch 제외, 관측 batch 대비 780개, LOO 960개를 계산한다.
- `bootstrap.py`: S40 포함·제외 각 10,000회 재표집을 수행한다. 이전 요약 6개 수치를 대조하고 재표집별 상세값과 행 인덱스를 보존한다.
- `figures.py`, `report.py`: 계산 결과에서 figure와 한국어 full methods HTML을 작성한다.
- `run_analysis.py`: 읽기→계산→재표집→독립 SVD 대조. 기존 보고서와 결과를 변경하지 않는다.
- `test_analysis.py`: 기존 full model LOO와의 일치, 20,000회 저장 covariance·공동 부호, 관측 대비, 분해 및 HTML 연결을 5개 검사로 확인한다.

```sh
<local-path-omitted> -m unittest discover -s code/scripts/261018_lianhua_pair -p 'test_*.py'
```

출력은 `results/final/261018_lianhua_pair/`이다. 그림·스타일은 HTML 안에 포함하고 코드·결과·원문은 상대 링크로 연결한다. 공유용 ZIP은 만들지 않는다.

## 문서 개정 (2026-10-19)

Cosearch `20c05cf`의 full-methods 기준으로 보고서의 측정량·표준화·regularization·LOO 설명, 그림 3c·4b의 읽는 방법과 함수별 근거를 보완했다. 분석 코드·원자료·CSV·그림은 변경하거나 다시 계산하지 않았다. 저장된 결과에서 `--report-only`로 HTML과 `report_sources.json`만 갱신한다.

별도 재현 경로는 아직 없는 **프로젝트 내부 폴더**로 지정한다. 계산→그림→HTML의 순서이며 새 HTML은 지정 폴더의 `report.html`이다. 기본 결과 폴더에 `--report-only`를 사용하면 기존 REPORT 261018을 갱신한다. `report_sources.json`은 HTML 생성 기록이며, 원 분석 실행 기록은 `analysis_metadata.json`에 보존한다.

목차는 참고 HTML의 왼쪽 고정 방식으로 변경했다. 개요·주요 결과, Methods, Results, 통합 해석, 코드와 재현 근거, 보조 자료·참고문헌으로 구성한다. `report_navigation.py`는 실제 h2·h3에서 목차를 생성한다. 기존 section·그림·표·수식의 앵커는 유지하고 변경한 절 번호를 본문 링크에도 반영했다. 화면 확인은 사용자가 담당하며 추가 computer use 검토는 하지 않는다.

시험액의 실제 성분 농도, 개별 시험 well 값, S40 공통 오차를 새로 만들지 않는다. 780개 batch 대비는 같은 40개 batch를 공유하므로 독립 반복 780개로 해석하지 않는다. 관측 potency 차이가 작다는 이유로 동일성이나 낮은 감도를 판정하지 않는다.
