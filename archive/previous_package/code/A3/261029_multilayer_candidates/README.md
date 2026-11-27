> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 같은 기존 A에 효과 후보 또는 조절 후보를 추가하는 다층 가상 비교

기존 `261029_multilayer_full/model.py`를 복사해 후보 경로만 확장한다. 제조·흡수·두 병렬 표적·기능 전달과 기준 A를 유지하고, 효과 후보는 직접 표적 입력을, 조절 후보는 A의 흡수 민감도와 선택적 평균 흡수 증가를 바꾼다. 모든 관계와 계수는 가상이다. 이전 계산·그림은 보존한다.

## 실행

프로젝트 루트에서 Python 3와 NumPy·SciPy·Matplotlib·markdown-it-py·BeautifulSoup를 사용한다.

출력 검수에는 Pillow와 Poppler의 `pdftoppm`, `pdfinfo`, `pdffonts`, `pdftotext`를 추가로 사용한다.

```sh
python3 code/scripts/261029_multilayer_candidates/analyze.py
python3 code/scripts/261029_multilayer_candidates/geometry.py
python3 code/scripts/261029_multilayer_candidates/verify.py
python3 code/scripts/261029_multilayer_candidates/plot.py
python3 code/scripts/261029_multilayer_candidates/visual_check.py
python3 code/scripts/261029_multilayer_candidates/build_report.py
```

출력은 `results/final/261029_multilayer_candidates/`다. 설정·모형 근거·도판 설계와 검수는 `define.md`와 `DESIGN.md`, 보고서의 Methods와 코드 대응표를 따른다. 분석은 가상 조건별 평균·variance를 적분하며 동물 또는 환자의 표본통계·p-value를 만들지 않는다. 같은 q는 후보 제조 성분량의 표준편차이고, q=0이어도 공유 흡수 변동이 남는다.

## 파일 역할

- `model.py`: 기존 전방 모형 복사·국소 확장. `legacy`는 이전 A+B를 재현하고 새 비교는 `A`, `effect`, `regulator`를 사용한다.
- `analyze.py`: 조건 격자·후보별 요약·평균–variance 선택·대표 단면 선정.
- `geometry.py`: 노출 좌표의 covariance·기능 민감도·국소 투영과 조건부 전체 variance.
- `verify.py`: 기존 모형 환원·물리 범위·극한·독립 적분·전체 표 검산.
- `plot.py`: 동일 표에서 후보 비교·성립 영역·기하학 도판 생성.
- `build_report.py`: 기존 용량 평면의 renderer를 복사하고 제목·목적지·CSV 표 합성·모바일 목차를 확장해 로컬 MathML HTML을 생성한다.
- `report_source.md`와 `report_data.py`: 보고서 본문 정본과 CSV 표 생성. `build_report.py`가 둘을 합쳐 결과 폴더의 `report.md`·`report.html`을 생성한다. 표의 숫자를 그림에서 읽지 않는다.
- `visual_check.py`: 최종 PDF의 150 dpi 렌더·폰트/치수와 흑백·protan/deutan RGB 행렬 근사 검수본을 생성한다.

같은 결과 폴더의 재실행은 그 결과만 재생성한다. 이전 다층·pH 결과를 삭제하거나 변경하지 않는다. 보존할 수정본은 별도 폴더로 지정한 후 실행한다. 2026-10-30 원고 초안에서는 `figure7_candidates`를 본문 Figure 7로, 나머지 세 도판을 연결된 보충자료로 채택했다. [배치와 그림별 질문](../../../obsidian/06_Plans/PLAN%20261030%20Figure%207%20본문과%20보충%20구성%20및%20원고%20연결.md), [결과·캡션](../../../obsidian/01_Paper/Results_MeanVariance.md#figure7-results), [상세 Methods](../../../obsidian/01_Paper/Methods_Multilayer_Candidate_Comparison.md), [보충 도판·수치표](../../../obsidian/01_Paper/Supplementary_Figure7_Multilayer.md)를 따른다. 보충 번호와 저널 규격의 최종 통합은 남았다.
