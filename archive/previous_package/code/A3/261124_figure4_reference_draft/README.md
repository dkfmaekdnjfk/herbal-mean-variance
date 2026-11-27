> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Figure 4 reference-based draft

## Question and Gate 0

같은 A량에 B를 추가할 때 absorption 조절은 mean 이득과 variance 감소를 함께 만들 수 있는가? 조절 작용이 약해지는 조건 및 saturation 전후와 처방 선택을 구별한다. 독자가 먼저 볼 비교는 d의 같은 조건 β 전후 연결과 e·f의 A 대비 variance 변화와 β 전후 비교이다.

새로 찾은 reference는 이번 시안의 설계 근거다. 이전 그림을 만들 때 참고한 것으로 소급하지 않는다. Reference의 과학적 대상과 우리 가상 model의 가정은 각각 설명한다. IF·피인용 수는 이번 선택 기준으로 확인하지 않았다. source report의 실제 그림과 통계 표현 안내를 확인한 후 아래 직접 대응 후보를 선정하고 원그림·caption·관련 식/Methods를 대조했다.

| 패널 | 비교와 원그림 | 적용·차이 |
|---|---|---|
| a | Zhao et al.2026, npj Precision Oncology10:346, Fig1, DOI10.1038/s41698-026-01512-z. 저자 설명 도식의 PK 경로와 PD 경로를 대조. | B가 A absorption을 바꾸는 경로와 target에 직접 들어가는 경로를 구별. 공유 Y와 β·α 함수 및 variance 조절은 우리 가상 model의 설정. 원도식 전체를 수정 없이 보존. |
| b | Frank2013, Biology Direct8:31, Fig1·Eq2–4, DOI10.1186/1745-6150-8-31. | 입력 S·상한 N·half-input m을 각각 e_B·β_max·0.25에 대응시키면 exponent1의 같은 함수. 작용의 대상과 계수 값은 우리 설정. |
| c | Thattai & van Oudenaarden2002, BiophysJ82:2943–2950, Fig4A/C·Eq23, DOI10.1016/S0006-3495(02)75635-X. | input–output transfer와 identity를 비교해 변동 전달을 읽음. 원문 cascade의 saturation/고정점과 우리 absorption의 β 편차 감소는 다른 함수·기전. 동일한 감소 원인을 입증하는 문헌으로 쓰지 않음. |
| d | Bauder et al.2021, Quantitative Finance21:221–242, Fig3·Eq29–33, DOI10.1080/14697688.2020.1748214. | 연속 parameter에 따른 expected return와 variance의 곡선을 같은 좌표에서 비교. 우리 축은 transpose하고 variance는 고정된 A variance로 나눔. 원문의 portfolio weights 추정과 우리 α·β 설정은 다름. |
| e·f | Greve et al.2009, ISMRM17 abstract1593, Fig2, 공식 학회 초록. | 조건별 기준 대비 variance 비를 막대 길이로 비교. 우리는 100×(비−1)로 A 기준을 0으로 옮겨 감소·증가의 방향과 크기를 표시. 원문은 physiological noise regression, 우리는 가상 biological X. |
| 별도 box plot | Krzywinski & Altman2014, Nature Methods11:119–120, Fig1·4c, DOI10.1038/nmeth.2813. | 같은 model 조건의 QMC F·G distribution. IQR·median·mean을 표시하고 variance 비교와 구별. |
| g | Yaesoubi & Kunst2024, MedDecisMaking44:770–786, Fig1D·NMB Lines, DOI10.1177/0272989X241262343. | 기준 대비 affine score와 upper envelope·교차점. ΔNMB=ωΔE−ΔC와 ΔU=Δmean−λΔvariance의 affine/argmax 구조가 대응. 비용/효과 추정 불확실성과 biological X variance의 의미는 다름. perfect-information 선은 사용하지 않음. |
| h | DARTH 저자 공식 darthpack 05 Analysis, Fig1.11, 05b Deterministic analysis. | parameter 구간별 최고 NMB 대안을 색 띠로 표현. 우리는 조건 행마다 λ에 따른 최고 U를 표시. 공식 튜토리얼 원그림이며 학술지 논문 figure로 표기하지 않음. |
| 보충 e·f 곡선 | Hu·Rappel·Levine2014, PhysRevE90:032702, Fig3a/b, DOI10.1103/PhysRevE.90.032702. | input SD에 따른 output variance 곡선. 원문 sensing variance와 우리 model의 A 대비 variance 비는 단위·분모가 다름. |

## Data and panel choices

기존 전체 입력 12,312·2,052·8,771행을 읽는다. d는 B SD0.05/0.28·β_max0/0.8에서 α0–0.75를151개 설정으로 실제 계산한다. 기존 α 설정4개의 표식16개는 원래 표와 대조해 유지한다. d의 폭을 기존44 mm에서77 mm로 늘린다. e·f는 기존 대표 B SD0.28에서 α0.25/0.5·β_max0/0.8의 설정4개를 A 대비 variance 변화율 막대로 표시한다. A 단독을 포함한 설정5개의 실제 F·G 값은 별도 box plot에 유지한다. 이 비교에는 β 작용 후 F/G 모두 감소하는 설정과 A 대비 감소가 실패하는 설정이 포함된다. σ_c,B0.05 및 전체57개 설정은 기존 연속 곡선과 g·h에 유지한다. 대표 사례는 전체 parameter 탐색 뒤 선택한 설명용 조건이다.

e·f의 variance와 별도 box plot은 model의 기존 동일32,768개 QMC 적분점에서 얻은 값이다. 기존 seed261029·power15·식·계수를 그대로 평가하여 숫자표의 mean·variance와 오차1e-13 이내인지 확인한다. e·f는 기존 설정의 값을 재사용하며 d의 추가 α 설정은 `alpha_continuum.csv`에 보존한다. 상자 Q1–Q3, median 선, mean 마름모, Tukey1.5IQR 수염과 모든 수염 밖 값. 별도 box plot의 상자 위 숫자는 각 단계 A 대비 variance 비다. 사용자 검토에 따라 수치 주석만으로 variance 감소를 전달하려던 방식을 고쳤다. 주 시안 e·f는 변화량을 막대 길이로 표현하며 같은 축 범위·0선을 쓴다. G와 F는 다른 단위이므로 별도 box plot의 상자 높이 자체를 단계 사이에서 비교하지 않는다.

g는 기존 score에서 같은 λ의 A score를 빼서 표시한다. 모든 대안에 같은 값을 빼므로 argmax·전환 경계는 같다. h의 기존21개 구간과 모든 조건8개를 유지한다.

## Modules and reuse

`data.py`, `mechanism.py`, `panels.py`, `selection.py`, `distribution.py`, `run_figure.py`는 직전 `261124_figure4_revision`에서 shell cp 후 필요한 부분만 수정했다. 기존 계산 로직·색 토큰·verification source hash를 재사용한다. 추가 α 평가·중심 이동 distribution은 `alpha_continuum.py`·`centered_distribution.py`다. HTML의 content·asset 구성은 `reference_content.py`, `build_html.py`로 분리한다. 원고·Word·PDF·이전 그림은 수정하지 않는다.

## Output and verification

`results/final/261124_figure4_reference_draft/`에 PNG·SVG·패널별 PNG·HTML·자료 대응표·references·verification을 저장한다. 폭183 mm·높이285 mm, 글씨10/9/12 pt·조건8 pt, 데이터선2.4 pt·축선1.2 pt를 공유한다. figure의 크기·라벨·배치는 최종 렌더에서 대조한다. Gate1–4의 검수 결과는 출력 verification.md에 남긴다. 새 구성에 대한 무정보 독립 검토 및 HTML 실제 렌더를 완료한 뒤 전달한다.

## 추가 사용자 검토: 연속 α 궤적

d의 넓어진 영역에서 연속 관계를 보려는 요청에 따라 α0–0.75를151개 설정으로 평가했다. B SD0.05/0.28·β_max0/0.8의 곡선4개이며 기존 동일QMC점·model을 사용한다. 기존 α0/0.25/0.5/0.75의 좌표16개와 원래 표의 일치를 검증한다. `alpha_continuum.csv`는 추가 계산표이며 원래 moments.csv는 유지한다. Reference는 Bauder2021 Figure3의 실제 연속 mean–variance 관계로 교체했고 Eq29–33을 확인했다. 원문의 efficient frontier와 우리의 parameter 궤적을 구별한다.

## 간격을 줄인 비교안 (2026-11-25)

e·f의 B SD 설명과 β 범례는 각1개로 합쳤고 가로축 눈금은 f에서 공유한다. e·f 그래프의 높이는17→23 mm이며 범주 배치의 빈 공간을 줄였다. 막대 표시 높이는 약1.86배다. Variance 변화의 가로축 범위−20–45%와 계산값은 유지했다. 구현은 `compact_layout.py`의 `variance_group()`이다.

현재 글자 설정은 `typography.py`에서 적용한다. 조건·하단 설명8→9.5 pt, 일반 글씨·눈금·범례9→10 pt, 제목·축 라벨10→11 pt, 패널 문자12→13.5 pt다. 수식 아래첨자는 SVG에서 최소5.6→6.65 pt다. g 폭은75 mm, h 높이는28 mm로 조정했고 h의 행 바깥 여백만 줄여 큰 글씨를 배치했다. 전체183×245 mm·계산값·데이터선·변화율은 유지한다. b·c의 가로축 라벨은 한 줄로 합쳤고 c의 세로축은 `A absorption / after regulation (%)`의 의미 단위로 나눴다. 아래의 글씨 유지 기록은 최초 compact 배치 단계다.

c의 그래프 폭은41→66 mm, e·f는50→60 mm로 넓혔다. 왼쪽 경계는 각각12 mm·10 mm 이동했다. c는 양쪽33–67% 축 범위를 유지한 직사각형 배치다.

`run_figure.py --compact`는 같은 plotting 함수와 저장된 계산표를 재사용한다. `compact_layout.py`에서 패널 위치·높이와 범례 위치만 조정한다. 폭183 mm·높이245 mm로 이전285 mm보다14.04% 짧다. 글씨·선 굵기·축 범위·자료 좌표는 유지한다. d의 SD 범례를 빈 영역 안에 두고 e·f는 x축 설명을 공유한다. 별도 출력은 `figure4_compact.png/.svg`·`metadata_compact.json`이며 이전 시안과 원고는 유지한다. 이 모드에서는 패널별 이미지·보충 그림을 다시 생성하지 않는다.

재현: `uv run --with numpy --with scipy --with matplotlib --with pillow python code/scripts/261124_figure4_reference_draft/run_figure.py --compact`

용량 후보 목록은 출력의 `cleanup_candidates.csv`다. Figure 4 검수 이미지25개·브라우저 스크린샷4개·Python cache31개 합계9,700,763 bytes를 확인했다. 별도261008 보고서의 인쇄 검토 PDF3개·다운로드 ZIP2개는242,108,780 bytes다. ZIP은 보존 묶음과 이름이 대응하지만 일부 내부 내용이 다르므로 보존본 대조 후 정리할 후보로 기록했다. 파일은 삭제하지 않았다.

## e·f 통합 시안 (2026-11-25)

질문은 같은 α·B 성분 SD에서 β 작용의 variance 감소가 saturation 전 G와 후 F에 어떻게 나타나는가이다. `merged_layout.py`가 기존 막대 8개를 α별 G→F 순서로 한 패널 e에 배치한다. 변화율은 각 단계 A 단독의 variance 대비 `100 × (비율 − 1)`이다. 기존 g·h는 표시 번호 f·g로 옮겼다.

b·c는 36 mm 높이와 제목 위치를 맞추고 너비를 72·59 mm로 배분했다. d의 범례 선을 늘렸고, 후보 범례는 f·g 중앙에 적용 범위와 함께 표시했다. 글씨 9.5/10/11/13.5 pt, 전체 183×245 mm, 데이터선·입력·계산값은 유지한다. 기존 시안과 원고는 변경하지 않는다.

표현 근거는 위 Greve2009 Figure 2의 조건별 상대 variance 막대이며, 다른 단계의 원래 variance 크기를 합치는 방식이 아니다. 같은 척도의 변화율과 각 단계의 A 기준을 유지한다. `figure4_merged.png/.svg`와 `metadata_merged.json`만 새로 저장하며 배열·보충 그림·Word·PDF는 생성하지 않는다.

검수: 기존 시안의 막대 8개·데이터선·입력 hash·선택 전환값과 일치, 역할별 글씨 크기 유지, b·c 제목 정렬과 글자 경계 확인. 독립 그림 검토 후 b 문자 충돌·e 단계 표기·공통 범례의 적용 범위를 수정했다. c는 전달 관계, d는 mean–variance 궤적, f는 대표 전환, g는 전체 선택 구간을 보여 주는 기존 역할을 유지했다. 수정된 e·g의 protan·deutan 모사와 흑백을 확인했다.

재현: `uv run --with numpy --with scipy --with matplotlib --with pillow python code/scripts/261124_figure4_reference_draft/run_figure.py --merged`

## 패널 내부 조건·범례 시안 (2026-11-25)

`inside_layout.py`가 통합 시안의 d·e·f 조건과 범례를 내부 빈 공간에 배치한다. d의 α 값은 기존 곡선 라벨로 유지하고 SD·β 범례를 안에 모았다. e의 고정 SD와 β 범례는 오른쪽, f의 고정 조건은 상단에 놓았다. f의 전환 안내선이 조건 문구를 지나지 않게 길이를 조정했다. 참고: 위 Hu2014 Figure 3의 패널 내부 설정값·범례 배치.

전체 높이 245→231 mm. 모든 그래프의 너비·높이·축 범위, 막대 8개의 길이와 두께, 데이터선 좌표, 글씨 9.5/10/11/13.5 pt, 입력 hash와 선택 전환값이 이전 통합 시안과 같다. 출력은 `figure4_inside.png/.svg`, `metadata_inside.json`이다. 기존 그림·원고는 유지한다.

재현: `uv run --with numpy --with scipy --with matplotlib --with pillow python code/scripts/261124_figure4_reference_draft/run_figure.py --inside`

## 열 간격과 d 너비 조정 (2026-11-25)

`--wider`: c를 6 mm, e를 2 mm 왼쪽으로 옮기고 d의 너비를 77→84 mm로 늘렸다. b–c 그래프 사이 간격은 27→21 mm, d–e는 29→20 mm다. d 범례의 행 간격과 선·문자 간격을 늘렸다. 전체 183×231 mm, 각 패널의 높이와 d 이외의 너비, 데이터·축 범위·입력 hash는 유지했다. 최종 SVG 글씨는 일반 9.5–11 pt·패널 문자 13.5 pt, 수식 아래첨자는 최소 6.65 pt로 확인했다. 출력: `figure4_wider.png/.svg`, `metadata_wider.json`.

재현: `uv run --with numpy --with scipy --with matplotlib --with pillow python code/scripts/261124_figure4_reference_draft/run_figure.py --wider`

d의 β 범례는 글자 좌표·크기를 유지하고 선 견본의 왼쪽만 줄였다. 최종 SVG에서 y축 선과 견본선 사이 여백 2.00 mm, 모든 글자 좌표·크기와 데이터 값의 일치를 확인했다.

261125 원고 반영: 확정 PNG를 vault의 figure_4.png로 연결하고 sources.json에 원본·hash를 기록했다. 본문 §2.2.3–2.2.4·§3.2.2–3.2.3과 caption을 a–g·σ_c,B·e_A/e_B에 맞췄다. 본문의 exposure 식은 기존 코드와 오차 1.2×10⁻¹⁶ 이내로 일치했다. Word·PDF와 다른 절·그림은 유지했다.

패널 a의 A·B 경로에는 각 성분의 component amount와 absorption fraction을 exposure에 연결하는 등식을 표시한다. 최종 PNG·SVG와 컨셉 문서의 패널 확대는 기존 경로에서 갱신한다.

패널 d 제목을 `Mean and variance as α varies`로 수정했다. 183 × 231 mm 출력에서 제목은 11 pt이며, PNG의 변경 픽셀은 제목 영역에 한정된다. SVG 제목의 텍스트, 기존 곡선 좌표와 축, 원고 이미지 및 컨셉 문서의 d 확대 이미지 2개를 대조했다.

## 교수님 초안 표기를 적용한 Figure 4 시안

`--notation`은 기존 `--wider`의 자료와 배치를 사용해 패널 a·d·e의 G와 F를 $a_f+\varepsilon_f$와 $f$로 표시한다. 출력은 `figure4_notation.png/.svg`다. 183 × 231 mm·300 dpi PNG와 SVG 렌더에서 새 수식과 라벨을 확인했다. 곡선 좌표, 축 범위, 막대 값과 선택 전환의 일치를 확인했다. 기존 적분점 32,768개와 조건 48개에서 재표기한 model output의 최대 절대 차이는 $1.1\times10^{-16}$이다.

시안에서 패널 d의 그래프 폭을 84 mm에서 88 mm로 늘렸다. d의 오른쪽 경계와 e의 행 라벨 사이에 3.91 mm를 확보했다. d의 β 범례 글자와 선 견본은 함께 오른쪽으로 2 mm, 우하단 판정 문구는 위로 1.5 mm 옮겼다. 범례에 흰 배경을 두어 A 기준 점선과 선 견본이 겹치지 않게 했다. PNG와 SVG에서 라벨 간격과 선 견본 위치를 대조했다.

재현: `uv run --with numpy --with scipy --with matplotlib --with pillow python code/scripts/261124_figure4_reference_draft/run_figure.py --notation`
