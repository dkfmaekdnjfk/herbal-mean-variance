# Figure 2 본초 추가의 mean과 variance 변화

## 질문과 비교

같은 A량에 같은 B량을 추가했을 때 mean 개선이 같아도 variance가 감소하거나 증가하는 이유를 설명한다. 패널 a는 결과, b는 기존 response와 전체 추가 변화의 관계, c는 variance 변화의 항별 합을 보여준다. 생물학적 parameter 추정이나 새 검정 없이 기존 가상 설정 3개를 모두 사용한다.

## 파일과 재생성

- `data.py`: 기존 `261030_figure2_conditions/model.py`를 import하고 `cases.csv` 전 행과 대조한다. 패널 b의 조건별 전체 범위도 같은 affine 함수에서 계산한다.
- `plot.py`: 공통 `_figstyle.py`의 색·글씨·선·패널 문자·푸터를 적용한다.
- `revise_manuscript.py`: 수정 전 사본과 hash를 보존하고 지정한 Markdown·Word 문단만 수정한다.
- `verify.py`: 기존 모멘트·표시 좌표·PDF·관련 원고 변경 범위를 확인한다.
- 결과: `results/final/261112_figure2_three_panels/`의 PNG·PDF·SVG·계산표·검수 기록.

프로젝트 루트에서 `python3 code/scripts/261112_figure2_three_panels/plot.py`로 그림을 재생성한다. 원고 수정과 검수 명령은 아래 완료 기록에 남긴다. 기존 그림과 계산표는 변경하지 않는다.

## 제작 전 설계

패널 a의 가로축은 최종 response(단위 없음), 세로는 기존 A와 추가 설정 2개다. mean 점과 ±1 SD 선은 표본 추정이 아니라 지정한 distribution의 정확한 모멘트다. 오른쪽 variance 비는 기존 A 대비 값이다.

패널 b의 가로축은 기존 response F₀, 세로축은 전체 추가 변화 Δ=F₁−F₀다. 같은 외생 조건에서 계산한 관계이며 동물 대응 관측이 아니다. 독립 균등 입력 전체 범위에서 가능한 Δ의 경계를 표시한다. 설정 2개의 조건부 mean은 동일하고 범위 폭만 다르다. 정규 타원이나 확률밀도·confidence interval로 그리지 않는다.

패널 c는 Var(Δ), 2Cov(F₀,Δ), 그 합인 최종 variance 변화의 항 3개를 공통 0 기준 막대로 표시한다. 모든 값을 기존 A의 variance로 나눈다. 마지막 막대는 최종 variance 비에서 1을 뺀 값이다. a의 최종 비와 혼동하지 않도록 정의한다. 조건색은 모든 패널에서 작은 추가 변화 variance는 파랑, 큰 variance는 주홍으로 유지한다. b의 경계 선종과 c의 막대 무늬로 색 외에도 구별한다.

전체 175 × 150 mm, 축·제목 10 pt, 눈금·범례·푸터 9 pt, 패널 문자 12 pt, 축선 1.2 pt, 자료선 2.4 pt를 시작값으로 한다. 기존 Figure 3의 실제 설정과 대조했다. 목표 저널은 미정인 학위논문 초안이다.

## 참고 figure와 차이

출처 보고서 `figure_design_report_v2_standalone.html`의 Furutachi·Gardères 사례와 실제 첨부 그림을 확인했다. Gove et al. (2023), Nature, DOI 10.1038/s41586-023-06394-w, Extended Data Fig. 1 원그림·caption과 Methods의 Reef surveys 및 Local land–sea human impacts and environmental factors를 로컬 PDF와 텍스트에서 읽었다. 패널 a는 Gove의 mean 점과 수평 SD 선을 참고한다. 원문은 지역별 mean ±2 SD이고 현재 그림은 가상 설정별 정확한 mean ±1 SD다. 원문의 n이나 추정 불확실성은 적용하지 않는다.

패널 b의 관계와 조건별 범위는 현재 Figure 3(`261029_case_figures/plot_figures.py:figure6`)의 조건부 곡선·전체 범위 표현을 같은 affine 설정에 적용한다. Gove의 SD 선과 다른 양이므로 패널과 caption에서 구별한다. Gardères Fig.6F의 표본 cloud·80% 타원은 균등 입력의 전체 범위를 표현하는 데 적절하지 않아 채택하지 않는다. 패널 c는 기존 SF6a의 공통 0 기준 부호 있는 막대를 추가 설정 2개로 확장한다. 그 합을 누적 waterfall로 바꾸지 않는다. IF·피인용 순위는 확인하지 않았으며 제작 근거로 사용하지 않는다.

## 보충자료 판단

SF6b의 κ–r 경계는 본문의 가상 설정 2개를 넘어, 보완이 과도할 때에도 감소가 불가능하다는 일반 범위를 보여주므로 보충자료에 유지한다. 정의·도출과 mean 손실 예를 보충자료 안에서 완결한다. 본문 식 (1)·(2)와 Figure 2를 읽는 데 κ·r은 요구하지 않는다. SF6c는 sensitivity 방향과 크기가 함께 다른 예이므로 고정 크기의 Noise Orthogonality 대조로 해석하지 않는다.

## 검수

실행 후 실제 검사 결과와 수정 이력을 `verification/`에 기록한다. 사람 독자 시험과 종이 인쇄는 수행하지 않는다.

### 2026-11-12 완료

- 기존 설정 3개의 mean·variance·covariance를 독립 수치적분과 대조했다. 최대 차이는 2.78×10⁻¹⁷이며 원래 입력 파일은 변경하지 않았다.
- 독립 그림 검토를 반영해 F₀·F₁의 뜻, 고정 A량·동일 B량, uniform distribution, SD와 전체 범위를 그림 안에 밝혔다. 흑백과 색각 시뮬레이션에서도 경계 선종·막대 무늬가 구별된다.
- Figure PDF는 175×150 mm, 축 글씨 10 pt·눈금 9 pt·패널 문자 12 pt다. PDF 자동 검수에서 위반은 0건이며 폰트를 모두 포함했다.
- 통합 Markdown·Word의 Methods·Results·caption과 SF6 caption, SM2를 수정했다. 본문의 κ·r 대신 추가 전후 response와 전체 변화로 설명한다. 기존 theorem·Noise Orthogonality·곡률식은 유지하고 수식 번호를 연결했다.
- Word에서 그림 8개 중 Figure 2만 바뀌었고 각주는 유지했다. PDF 전체 44쪽의 축소 배치와 관련 페이지를 개별 확인했다. 상세 기록은 `verification/QA.md`를 참조한다.
- 재검수: 번들 Python에 `/tmp/figure2-verification-deps`를 PYTHONPATH로 지정하여 `verify.py`를 실행한다. 필요한 라이브러리는 NumPy·Pillow·Colorspacious·python-docx·pypdf·PyMuPDF다. 임시 설치 경로는 영구 의존성 위치가 아니다.
- `revise_manuscript.py`는 이미 실행했다. 이 파일은 원고를 다시 덮어쓰는 일상 재생성 명령이 아니며 수정 전 사본이 있으면 중단한다. `render.py`는 현재 Word를 렌더링하고 목차 페이지를 확인한다.
