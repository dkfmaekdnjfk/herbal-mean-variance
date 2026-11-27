# 261126b 본문 그림 5개 구성: 새 Figure 4·5의 제작과 검수

`PLAN 261126g`의 Track 1이다. 교수님 피드백(2026-11-26)에 따라 결과를 서론의 질문 3개에 대응시키고, 구 Figure 4·6·7의 패널을 새 Figure 4(질문 2)와 새 Figure 5(질문 3)로 다시 묶었다. 계산은 다시 하지 않았고 구 그림의 스크립트·결과·원고 파일은 수정하지 않았다. 쓰기 경로는 `code/scripts/261126b_merged_figures/`와 `obsidian/99_Assets/figures/manuscript_261126b/`뿐이다.

상태: **시안**. Gate 표의 '참고 원그림과 나란히 대조' 미수행과 열린 결정 2개가 정리되기 전까지 완성본으로 취급하지 않는다. 실제 독자 시험은 완성 조건이 아니다.

## Gate 0: 질문과 구성

| 그림 | 질문 | 독자가 먼저 볼 관계 |
|---|---|---|
| Figure 4 | 본초를 추가한 처방의 반응이 추가 전 처방보다 안정적인가 | a–c: 가상 모델에서 분산 비가 1 아래로 내려가는 조건과 1을 넘는 조건이 함께 있다. d–i: 출판 동물실험의 점이 분산 비 1의 위와 아래에 모두 있다 |
| Figure 5 | 평균과 분산을 함께 평가하면 어느 처방이 선택되는가 | a–b: λ가 커지면 최고 점수 처방이 효과 후보에서 조절 후보로 바뀐다. c–f: 같은 전환이 Compound Xueshuantong capsule 배합 S2·S5·S3에서 나타난다 |

| 새 패널 | 구 패널 | 그리는 함수 | 입력 |
|---|---|---|---|
| 4a | 구 4a | `261124_figure4_reference_draft/mechanism.schematic(professor_notation=True)` | 없음(도식) |
| 4b | 구 4d | `…/alpha_continuum.plot` | `results/final/261124_figure4_reference_draft/alpha_continuum.csv` |
| 4c | 구 4e | `…/merged_layout.merge_variance`, `…/inside_layout.internal_e` | `results/final/261124_figure4_reference_draft/distribution_summary.csv` |
| 4d–i | 구 6b–g | `261126_figure56_revision/figure6.draw_experiment` | `261111_cnki_fig6`의 표 전사 자료, 점 263개 |
| 5a | 구 4f | `…/selection.score_curves` | `results/final/261031_beta_ablation/moments.csv`, `choice_intervals.csv` |
| 5b | 구 4g | `…/selection.choices` | `moments.csv`, `choice_intervals.csv` |
| 5c–f | 구 7a–d | `cxc_panels.draw` (`261029_cxc_figure8_rcei/figure.py`를 `cp`한 뒤 수정) | `results/final/261025_cxc_mean_variance/` 표 3개 |

- 코드 재활용: 4a·4b·4c·4d–i·5a·5b는 기존 함수를 import해서 호출한다. 구 Figure 7의 스크립트는 함수가 없는 실행 스크립트여서 복사한 뒤 축을 인자로 받는 함수로 바꿨다. 입력 필터, 좌표, 구간, 선택 빈도 행렬은 원본과 같다.
- `261124`의 `data.py`와 `261111`의 `data.py`는 모듈 이름이 같다. `common.model_modules()`가 모델 쪽 모듈을 먼저 불러온 뒤 `sys.modules`에서 이름을 비운다.
- `selection.score_curves`와 `selection.choices`는 호출할 때 CSV를 저장한다. `selection.OUT`을 `code/scripts/261126b_merged_figures/tables/`로 바꿔 `261124` 결과 폴더에 다시 쓰지 않게 했다.

구 그림에서 제외한 것: 구 4b(Hill 관계), 구 4c(조절 전후 흡수율), 구 6a(영역 4개의 모식도). 구 Figure 5(연화청온)는 본문·부록에서 모두 제외하는 결정이어서 다루지 않았다.

참고 그림: 패널별 참고 원그림은 구 그림의 기록을 이어받는다(`261124_figure4_reference_draft/README.md`의 패널별 표, `261029_cxc_figure8_rcei/README.md`의 참고 문단). 가상 모델 패널과 출판 동물실험 패널을 한 그림에 세로로 묶는 구성에 대한 참고 원그림은 새로 찾지 않았다. **미수행**이다.

### Figure 4의 상단 배치: 3열 시안에서 2단 배치로 변경 (2026-11-26, 사용자 검토)

첫 시안은 `PLAN 261126g`의 지시대로 a·b·c를 1행 3열에 배치했고, 170 mm 폭의 구 4a를 72 mm 폭의 두 열 도식으로 다시 그렸다. 사용자가 "a 패널은 너무 보기 어려운걸"이라고 지적했다. 현재 배치는 구 4a를 원고에 실린 가로 도식 그대로 맨 위 전체 폭(170 × 27 mm)에 배치하고, b(88 × 38 mm)와 c(50 × 38 mm)를 아래 한 행에 배치한다. b의 α 곡선 라벨과 범례 2개, c의 범례는 구 Figure 4와 같은 패널 안 배치다. 그림 높이는 268.8 mm에서 292.8 mm가 되었다. 3열 시안의 그림과 스크립트는 저장소에 유지하지 않았다.

### Figure 5의 색과 오른쪽 열 (2026-11-26, 사용자 검토)

- a–b의 회색·주황색·파란색(A 단독·효과 후보·조절 후보)이 c–f에서 S5·S3·S2로 다시 쓰여 뜻이 달라졌다. 사용자가 "figure5의 색상이 헷갈릴 순 있을 것 같다"고 확인했다. c–f의 선택 배합 3개를 `_figstyle`의 `C_GREEN`(S2), `C_PURPLE`(S5), `C_ORANGE`(S3)로 바꿨고, 선택되지 않은 배합 6개는 회색이다. c에서 S5의 점 크기를 S2·S3과 같은 크기로 맞췄다. e의 선택 빈도는 파란색 농도에서 회색 농도로 바꿨고, 칸 글자는 60% 초과에서만 흰색이다.
- 사용자가 c·f와 d·e 사이의 간격이 크다고 지적했다. d와 e의 왼쪽 경계를 112 mm에서 106 mm로 옮겨 폭을 넓혔다(d 51.2 → 57.2 mm, e와 색 눈금 58.6 → 68 mm). d·e의 패널 문자는 b의 패널 문자와 같은 91 mm에 놓인다.
- a–b의 범례는 두 패널 위 가운데에 `a–b:` 표시와 함께 유지했다.

## 출력 크기와 글자

| 그림 | 크기 | Word 삽입 크기(본문 폭 132 mm, 높이 상한 150 mm) | 그림의 9 pt 글자 |
|---|---|---|---|
| Figure 4 | 183 × 292.8 mm | 93.8 × 150.0 mm | 4.6 pt |
| Figure 5 | 183 × 207.9 mm | 132.0 × 150.0 mm | 6.5 pt |
| 구 Figure 6(비교) | 183 × 247 mm | 111.1 × 150.0 mm | 5.5 pt |

Figure 4의 높이 상한을 바꿀 때의 삽입 크기는 다음과 같다(`verification.json`의 크기에서 계산).

| 높이 상한 | 삽입 크기 | 그림의 9 pt 글자 |
|---|---|---|
| 150 mm | 93.8 × 150 mm | 4.6 pt |
| 178 mm | 111.3 × 178 mm | 5.5 pt (구 Figure 6과 같은 산점도 크기) |
| 197 mm(본문 높이) | 123.1 × 197 mm | 6.1 pt |

- 글자 역할은 두 그림 공통이다: 패널 문자 12 pt, 제목과 축 이름 10 pt, 눈금·범례·패널 안 글자 9 pt, 하단 주석 8 pt. 구 Figure 4의 9.5/10/11/13.5 pt는 구 Figure 6·7의 역할 크기에 맞췄다. 축선 1.2 pt, 모델 곡선 2.4 pt, 기준선 1.1 pt.
- 산점도 6개의 축 크기는 구 Figure 6과 같다(42.09 × 35.07 mm). 행 간격은 59.8 mm에서 60.6 mm가 되었다. `draw_experiment`가 제목 위치를 그림 높이의 비율로 계산하므로, 높이가 247 mm에서 292.8 mm로 달라진 만큼 제목이 축에서 2.3 mm 멀어진다.
- Figure 4의 하단 주석은 2행이다. `FIGURE_STYLE.md`는 재현 정보를 하단 주석에 기재하게 하지만, 높이 상한이 있는 지면에서는 주석 1행(3.5 mm)마다 패널 9개가 함께 줄어든다. 기본 흡수율의 평균·SD, $\beta_{\max}$의 뜻, 기준선 위 점의 집계 규칙은 `captions_draft.md`의 캡션으로 옮겼다.
- Figure 5의 라벨 5개는 축 높이가 56 mm에서 44 mm로 줄면서 겹쳐 위치만 옮겼다(c의 S1·S3·S4, f의 Model mean·Normal mean). 점의 좌표는 그대로다.
- 눈금 굵기: 구 Figure 7은 눈금선 0.8 pt였고 새 Figure 5에서는 모델 패널과 같은 1.2 pt다.
- λ 표기: 구 Figure 7의 축 이름은 기울임 λ였고 새 Figure 5에서는 a·b와 같은 직립 λ다.

## 실행

```bash
python3 code/scripts/261126b_merged_figures/figure4.py
python3 code/scripts/261126b_merged_figures/figure5.py
python3 code/scripts/261126b_merged_figures/copy_existing.py
python3 code/scripts/261126b_merged_figures/verify.py <검토용 렌더를 저장할 폴더>
```

`copy_existing.py`는 Figure 1·2·3(`manuscript_261110`)과 Figure A1(`manuscript_261126`)을 `manuscript_261126b/`로 복사하고 그림 6개의 출처와 SHA-256을 `sources.json`에 기록한다. 그림을 다시 그리면 `copy_existing.py`와 `verify.py`를 다시 실행한다.

출력: `manuscript_261126b/figure_{1,2,3,4,5,A1}.png`, `figure_{4,5}.svg`, `captions_draft.md`, `sources.json`, `validation.json`. 스크립트 폴더: `verification.json`, `text_bounds/`, `tables/`.

## Gate 1–4 기록 (2026-11-26)

| Gate | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 4b의 표식 16개 | 통과 | `alpha_continuum.csv`의 α=0·0.25·0.5·0.75 행이 `261031_beta_ablation/moments.csv`와 오차 1e-13 이내(`verify.check_figure4`) |
| 1 | 4c의 막대 8개 | 통과 | 막대 값이 `moments.csv`의 해당 행에서 계산한 100×(비−1)과 오차 1e-9 이내 |
| 1 | 4d–i의 점 263개 | 통과 | `validation.compare_figure6_rows`로 모든 필드를 `fig6_main_v15_plot_data.csv`와 대조. 영역별 집계·쌍 수·지표 수·군당 n·축 범위가 `manuscript_261126/validation.json`의 Figure 6 기록과 같음 |
| 1 | 5a–b | 통과 | `tables/score_curves.csv`, `tables/choice_display.csv`가 `261124` 결과 폴더의 `score_curves.csv`, `choice_display.csv`와 일치. 전환 λ = 38.782 |
| 1 | 5c–f | 통과 | WBV 9개 배합과 RCEI 3개 배합의 평균·분산이 `moments.csv`와 일치, 선택 구간 S2·S5·S3, 선택 빈도 열 합 100% |
| 1 | 입력 보존 | 통과 | 모델 코드와 `261031` 표의 SHA-256이 `preserved_sources.json` 기록과 같음. 구 그림 폴더 11개에 2026-11-26 16:13 이후 수정된 파일 없음(`verification.json`의 `sources_newest_mtime`). `preserved_sources.json`에 있는 261110 원고 1개는 `preserved_sources.json` 기록 뒤에 편집된 파일이며 그림의 입력이 아니어서 대조에서 제외 |
| 2 | 글자의 캔버스 이탈 | 통과 | `common.record`가 모든 글자의 경계를 검사 |
| 2 | 300 dpi 전체와 상단 패널 확대 | 확인 | PNG를 직접 열어 확인. 2단 배치에서 수정한 것: 4b의 σ 범례와 β 범례의 겹침, β 범례의 흰 배경이 곡선 시작 부분을 가리던 문제(범례 2개를 9 pt 행 간격으로 다시 배치) |
| 2 | 인쇄 크기 150 dpi | 확인 | 높이 상한 150 mm 기준 렌더(Figure 4는 93.8 mm 폭)를 열어 확인. 글자는 판독되지만 Figure 4의 9 pt 글자가 4.6 pt여서 작음. 열린 결정 'Figure 4의 인쇄 크기' |
| 2 | 색각·흑백 | 일부 확인 | Machado 2009 행렬(severity 1.0)을 `verify.renders`에 직접 구현. 색 변경 뒤 Figure 5의 deutan 렌더를 열어 확인: S3과 a–b의 효과 후보는 구분됨. S2의 초록색은 deutan에서 회갈색이 되어 선택되지 않은 배합의 회색과 가까우며, S2는 직접 라벨·점 크기·구간으로 식별됨. 데이터 시각화 스킬의 `validate_palette.js`는 파일을 찾지 못해 실행하지 않음. colorspacious는 설치되어 있지 않아 쓰지 않음. 2단 배치 Figure 4의 색각·흑백 렌더는 열어 보지 않음(색은 3열 시안과 같음) |
| 3 | SVG 크기와 글자 | 통과 | SVG의 폭·높이가 기록한 mm와 일치, 글자는 `<text>` 요소로 저장, 패널 문자 a–i와 a–f 순서 확인 |
| 3 | PDF | 해당 없음 | 원고 삽입 형식은 PNG이며 PDF는 만들지 않음 |
| 4 | 독립 무정보 검토 | 3열 시안에 수행 | 그림마다 별도 에이전트 1개. 아래 두 절. 2단 배치와 색 변경 뒤에는 다시 수행하지 않음 |
| 4 | 실제 독자 시험 | 미실시 | |
| 4 | 참고 원그림과 나란히 대조 | 미수행 | 묶음 구성의 참고 원그림을 찾지 않음. 구 Figure 4와 새 4a–c는 각각 열어 내용을 대조했고, 같은 표시 크기로 나란히 놓은 비교는 하지 않음 |

### 독립 무정보 검토: Figure 4 (3열 시안)

그림 파일 2개(300 dpi 전체, 인쇄 크기)만 제공했다. 자료·축·범례의 불일치 지적은 없었다. 점 수 합계와 4b–4c의 값 대응은 검토자가 그림에서 다시 계산해 일치를 확인했다. a·b·c의 배치 지적 3개(조절 화살표의 대상, α 기호 범례와 세로 점선의 겹침, c의 범례 부재)는 2단 배치에서 구 Figure 4의 배치로 돌아가면서 해당하지 않게 되었다.

| 패널 | 지적 | 판단 | 처리 |
|---|---|---|---|
| b | α=0의 점이 A와 겹쳐 하나로 보임 | 자료 그대로임. α=0·$\beta_{\max}$=0은 분산 비가 1이고 평균이 A와 같음(`alpha_continuum.csv`) | 캡션에 1문장 추가 |
| a–c와 d–i | 파란색·주황색의 뜻이 a(후보 종류), b–c($\beta_{\max}$), d–i(추가한 본초)에서 서로 다름 | 타당. 구 Figure 4와 구 Figure 6의 색을 그대로 합친 결과 | **미해결**. 열린 결정 'Figure 4 안에서 달라지는 색의 뜻' |
| d–g | 가로축 이름이 아래 행(h·i)에만 있음 | 구 Figure 6과 같은 배치 | 유지 |
| e | 점 81개가 0과 1 근처에서 겹침 | 구 Figure 6과 같음. 오른쪽 상자의 집계가 점의 겹침을 보완함 | 유지 |
| f·g·h | 축 끝에 닿아 보이는 점 | `draw_experiment`가 모든 점이 축 범위 안에 있음을 assert로 검사 | 유지 |
| a–c와 d–i | 모델과 동물 자료의 연결이 그림에서 보이지 않음 | 두 묶음은 같은 질문의 다른 근거이며 축이 다름. 연결은 본문 3.2절이 담당 | 유지 |

### 독립 무정보 검토: Figure 5 (색 변경 전)

자료·축·범례의 불일치 지적은 없었다. 캔버스 밖으로 잘린 글자도 없었다.

| 패널 | 지적 | 판단 | 처리 |
|---|---|---|---|
| a–b와 c–f | 회색·주황색·파란색이 a–b와 c–f에서 다른 대상을 가리키고, λ가 커질 때의 색 순서가 b와 d에서 반대임 | 타당 | c–f의 선택 배합 색을 초록색·분홍색·황색으로 변경 |
| c | 회색이 선택되지 않은 배합 6개와 선택된 S5에 함께 쓰임. S5의 점 크기가 c와 f에서 다름 | 타당 | S5에 고유 색을 지정하고 c에서 점 크기를 S2·S3과 같게 변경 |
| e | 색 눈금의 파란색이 S2의 파란색과 같은 계열 | 타당 | 회색 농도로 변경 |
| a·b와 d·e | λ가 a·b의 축 이름에서는 직립, d·e에서는 기울임 | 타당 | d·e의 축 이름과 하단 주석을 직립 λ로 통일 |
| b | $\beta_{\max}$=0.8 행 아래의 연한 회색 선 | 조건 2행씩을 구분하는 구 4g의 가로선 | 유지 |
| c | S1의 지시선이 S2의 세로 구간을 지남 | 구 Figure 7과 같은 배치 | 유지 |
| d·e | e의 λ 3개(0, 0.83, 2.67)가 d의 축에 표시되지 않음 | 구 Figure 7과 같음. 캡션에 λ 3개를 기재 | 유지 |
| a·b와 d·e | a·b의 λ는 단위가 없고 d·e의 λ는 (mPa s)⁻¹임 | 모델 출력은 단위가 없고 WBV는 mPa s여서 λ의 단위가 다름. 축 이름에 표시되어 있음 | 유지 |

## 열린 결정

1. **Figure 4의 인쇄 크기.** 높이 상한 150 mm를 유지하면 Figure 4는 93.8 × 150 mm로 삽입되고 산점도는 구 Figure 6보다 16% 작게 인쇄된다. 높이 상한 178 mm에서 구 Figure 6과 같은 크기가 되고, 본문 높이 197 mm를 모두 쓰면 123.1 mm 폭으로 삽입된다. Figure 4의 캡션 초안은 그림과 같은 쪽에 들어가지 않는 분량이다. 그림 높이 상한 150 mm는 Track 3의 Word 서식 스크립트가 정하는 값이다.
2. **Figure 4 안에서 달라지는 색의 뜻.** 파란색과 주황색이 a(후보 종류), b–c($\beta_{\max}$), d–i(추가한 본초)에서 서로 다른 대상을 가리킨다. 구 그림의 색을 유지했고 바꾸지 않았다.
