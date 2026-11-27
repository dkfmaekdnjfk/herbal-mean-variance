> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 261127 Figure 4 시안: 동물실험 7건 (신기환 실험 추가)

계획: `obsidian/06_Plans/PLAN 261127 문헌 선정 기준의 비교 분류 전환과 신기환 실험 포함.md`

상태: 2·2·3 배치(`figure4_rows_2_2_3.py`)를 사용자가 확정했다(2026-11-27). 4행 시안과 3열 시안은 채택하지 않았다. 자료 점검과 검수(계획 문서 B2–B3)를 같은 날 수행했고, 무정보 검토에 따라 패널 b의 라벨 1개와 패널 g의 가로축 눈금을 고쳤다. 원고의 그림(`obsidian/99_Assets/figures/manuscript_261126b/figure_4.*`)과 `261126b_merged_figures/`는 수정하지 않았다.

## 무엇을 알아보는 그림인가

문헌 포함 기준을 설계 조건만으로 정하면 전문을 검토한 7편이 모두 대상이 된다. 결과값 기준으로 제외했던 신기환 분해방 실험(Li Shengzhi 2004, 비교 40개)을 패널 j로 포함했을 때 분산 비의 분포가 어떻게 보이는지 확인한다.

## 파일

| 파일 | 내용 |
|---|---|
| `figure4.py` | `261126b_merged_figures/figure4.py`를 `cp`한 뒤 수정. 변경: 패널 j 추가, 산점도 4행, 출력 경로, 제목·범례 높이 보정 |
| `shenqi.py` | 새로 작성. 신기환 실험의 정의(`261111_cnki_fig6/data.py`의 SETS 항목과 같은 키), A 용량 허용 오차 검사, 눈금 밖 점 표시 |
| `counts.py` | 새로 작성. 실험 6건·7건의 비교 수 집계. 6건 집계가 원고 수치(25쌍, 지표 71개, 비교 263개, 기준선 위 20개, 189·97·92·43개)와 같은지 `assert`로 확인 |
| `tables/counts_by_experiment.csv` | 실험별·합계 집계 |
| `tables/shenqi_rows.csv` | 신기환 비교 40개의 좌표 |
| `text_bounds/figure_4.json` | 그림 안 글자의 위치 기록 |

출력: `obsidian/99_Assets/figures/manuscript_261127_seven_experiments/figure_4.png`·`.svg`, `validation.json` (183 × 353.4 mm).

## 3열 시안 (261127, 사용자 요청 "2열 구성을 3열 구성으로")

| 파일 | 내용 |
|---|---|
| `figure4_three_columns.py` | 이 폴더의 `figure4.py`를 `cp`한 뒤 수정. 산점도 3열 3행(3 + 3 + 1), 축 36 × 30 mm |
| `panel3.py` | `261126_figure56_revision/figure6.py`의 `draw_experiment`(218–316행)를 복사한 뒤 배치만 수정. 제목 2줄, 범례는 열 안에서 줄바꿈, 영역별 집계 상자는 축 오른쪽에 세로로 배치 |

출력: `figure_4_three_columns.png`·`.svg`(183 × 294.5 mm). `validation.json`에는 `figure_4`와 `figure_4_three_columns` 항목이 함께 기록된다.

패널 k(새 패널): 패널 d–j의 비교 303개를 한 축에 한 색으로 그리고 영역별 합계(작성 당시 정상군 방향 이동 222개 = 분산 감소 108개 + 증가 114개, 반대 방향 60개)를 상자로 표시한다. 합계가 `counts.py`의 수치와 같은지 `assert`로 확인한다. 패널 j 옆의 빈 칸 2개에 놓여 x축 이름은 맨 아래 행(j, k)에만 붙는다.

4행 시안과 다른 점: 패널 옆에 있던 쌍 수·지표 수·군당 표본 수·점 수·기준선 위 점 수를 그림에 표시하지 않는다(같은 수치가 원고 Table C1에 있다). `INFO_TABLE = True`로 두면 패널 j 옆에 표로 표시한다. 점, 색, 상자 안 숫자, 축 범위는 같은 함수와 같은 자료를 쓴다(`compare_figure6_rows(all_rows[:263])` 통과).

## 2·2·3 배치 (261127, 사용자 요청 "데이터가 많은 실험을 2·2에, 적은 실험을 3에", 같은 날 사용자가 확정)

| 파일 | 내용 |
|---|---|
| `figure4_rows_2_2_3.py` | `figure4_three_columns.py`를 `cp`한 뒤 수정. 산점도 행을 패널 2개·2개·3개로 배치. 패널은 비교 수가 많은 순서로 다시 배열했다(261127 사용자 결정, 원고의 참고문헌 번호도 이 순서로 바꿀 예정) |

출력: `figure_4_rows_2_2_3.png`·`.svg`(183 × 294.5 mm), `validation.json`의 `figure_4_rows_2_2_3` 항목.

- 1–2행(d 치자백피탕 81개, e 도인–대황 60개, f 황기–갈근 40개, g 신기환 40개): 축 62 × 34 mm, 제목 1줄.
- 3행(h 금작근 30개, i 당귀–홍화 랫드 36개, j 당귀–홍화 마우스 16개): 축 34 × 30 mm, 제목 2줄. 같은 학위논문의 두 실험을 붙여 두려고 금작근을 당귀–홍화 랫드 앞에 두었다. 맨 아래 행이 채워져 x축 이름은 h, i, j에만 붙는다.
- 점의 자료 대조(`compare_figure6_rows`)는 원래 실험 순서로 수행한다.
- 3열 시안의 패널 j 옆 표와 합산 패널 k는 사용자 의견에 따라 두지 않았다(`figure4_three_columns.py`에는 합산 패널 k가 남아 있다).

## 실행

```bash
python3 code/scripts/261127_figure4_seven_experiments/counts.py
```

```bash
python3 code/scripts/261127_figure4_seven_experiments/figure4.py
```

```bash
python3 code/scripts/261127_figure4_seven_experiments/figure4_three_columns.py
```

```bash
python3 code/scripts/261127_figure4_seven_experiments/figure4_rows_2_2_3.py
```

## 자료 대조

- 기존 실험 6건의 점 263개는 `261111` v15 그림 자료와 모든 열이 같다(`figure4.py`의 `compare_figure6_rows(all_rows[:263])`).
- 신기환 40개는 `results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv`의 `cnki:LiShengzhi2004_Shenqiwan_thesis` 행이며 x와 분산 비는 기존 함수 `run_main_overview.prepare`가 계산한다.
- 신기환 실험의 A 용량: 육미군 6.66 g/kg은 신기환군 안의 육미 용량 6.75 g/kg보다 1.3% 적다(`ft/cnki_LiShengzhi2004_Shenqiwan_thesis.txt:1347-1354`). `data.load_set`의 일치 검사(1e-9)를 통과하지 못하므로 `shenqi.tolerant`가 허용 오차 1.5%로 검사하고 차이를 기록한다.
- 혈청 칼슘(표3)은 정상군 2.83, 모델군 2.84 mmol/L로 간격이 0.01이다. 비교 2개의 x가 −16과 −12가 되어 패널 눈금 밖이다. 자료와 영역 집계에는 남기고, 패널에서는 왼쪽 끝의 삼각형과 x 값으로 표시했다.

## 자료 점검과 검수 (261127, 계획 문서 B2–B3)

| 파일 | 내용 |
|---|---|
| `audit_shenqi_points.py` | `261111_cnki_fig6/audit_points.py`를 `cp`한 뒤 입력만 변경. 신기환 비교 40개의 반올림·극단 변동계수 점검. 기준은 원본과 같다 |
| `check_shenqi_n_from_anova.py` | 새로 작성(`261111_cnki_fig6/check_nie_n_from_p.py`의 반올림 범위 방식을 참조). 원문의 SAS 분산분석 출력과 표 1의 표본 수 대조 |
| `shenqi_direction_check.py` | 새로 작성. 지표 20개의 가로축 방향과 원저자 서술 대조. 인용문이 기재한 행에 있는지 `assert`로 확인 |
| `tables/shenqi_point_flags.csv`, `shenqi_point_summary*.csv` | 점검 결과: 반올림 표시 0개, 극단 변동계수 표시 0개 |
| `tables/shenqi_n_from_anova.csv` | 표본 수 배정 146가지의 재현 여부. 인쇄된 표본 수(10·10·9·9)는 전체 평균, 오차 제곱합, 모델 제곱합을 재현한다. 요인별 제곱합은 재현되지 않는다 |
| `tables/shenqi_direction_check.csv` | 일치 17개, 반대 1개(혈청 알칼리성 인산분해효소), 원저자 서술 없음 2개(혈청 칼슘, 혈청 인) |

- 전사 대조: 표 1–7의 칸 100개를 쪽 이미지 p-43, p-45, p-46과 대조했고 모두 일치했다.
- 본문 삽입 크기: 120.6 × 194.0 mm(`thesis_style.py:138`, `325`의 전면 배치 규칙), 9 pt 글자 5.9 pt. 인쇄 크기 렌더로 전체와 d–g, h–j 영역을 확인했다.
- 무정보 검토(독립 에이전트, 그림 파일만 제공): 지적 16개 중 2개 수정. 패널 b의 "α = 0.75" 라벨을 빈 파란 삼각형 아래로 옮겼고, 패널 g의 가로축 눈금 간격을 0.5로 바꿨다. 판정은 계획 문서 B3에 있다.
- PDF 사전 점검은 수행하지 않았다(PDF 미생성).
- 개선 방향(261127 사용자 결정): 혈청 알칼리성 인산분해효소 1개는 원저자가 개선으로 기재한 방향(증가)을 가로축의 양의 방향으로 둔다. `shenqi.py`의 `AUTHOR_DIRECTION`과 `author_direction`이 `run_main_overview.prepare`의 결과에 적용하므로 `counts.py`, 그림 스크립트 3개, `audit_shenqi_points.py`가 같은 방향을 쓴다. 실험 7건의 집계는 $x>0$ 224개(분산 감소 110개, 증가 114개), $x<0$ 58개다. `tables/shenqi_rows.csv`의 `x_direction_source` 열과 `tables/shenqi_direction_check.csv`의 `x_direction_used` 열이 적용 여부를 기록한다. 근거는 계획 문서 3절에 있다.

```bash
python3 code/scripts/261127_figure4_seven_experiments/audit_shenqi_points.py
```

```bash
python3 code/scripts/261127_figure4_seven_experiments/check_shenqi_n_from_anova.py
```

```bash
python3 code/scripts/261127_figure4_seven_experiments/shenqi_direction_check.py
```

## 비교 전체 표와 원고 수치 대조 (261127, 계획 문서 C1–C5)

| 파일 | 내용 |
|---|---|
| `make_supp_table_seven.py` | `261111_cnki_fig6/make_supp_table.py`를 `cp`한 뒤 수정. 신기환 40행을 더한 비교 303행 표와 지표 91개 방향 대조표를 만든다. 기존 263행은 2026년 11월 12일 판 표와 모든 열의 값이 같은지 `assert`로 확인한다 |
| `check_manuscript_numbers.py` | 새로 작성. 원고 Table C1의 7행과 2.3.1절·3.2.2절의 수치를 303행 표와 대조하고, 공개 보충자료의 사본이 303행 표와 같은지 확인한다 |

출력: `results/final/261127_seven_experiments_supp/all_comparisons.csv`(303행, 52열), `endpoint_direction_check.csv`(91행), `metadata.json`.

- 패널 문자와 식별자(`comparison_id`)는 원고 Figure 4의 패널 d–j를 따른다. 2026년 11월 12일 판 표의 식별자(옛 Figure 6의 패널 b–g)는 `comparison_id_261112` 열에 있다.
- `x_shift_over_gap`은 모든 행에서 평균 차이를 정상군과 모델군의 차이로 나눈 값이다. `x_improvement`는 그림의 가로축 값이며, `x_direction_source`가 `author`인 2행(신기환 혈청 알칼리성 인산분해효소)에서만 `x_shift_over_gap`과 부호가 반대다.
- 표에서 다시 센 집계: 기준선 위 21개, 개선 방향 이동 224개(분산 감소 110개, 증가 114개, 절반 이하 45개), 반대 방향 58개. 원고 2.3.1절·3.2.2절의 수치와 같다(`check_manuscript_numbers.py`).
- 원저자 방향 대조: 지표 91개 중 일치 87개, 반대 1개, 서술 없음 3개.
- 부록 생성 스크립트(`261126b_build_and_verify/prepare_appendix.py`)와 부록 초안은 병합 전의 실험 6건 기록이어서 다시 만들지 않았다. 다시 실행하면 원고의 전체 RIS(41편)를 부록 7편의 RIS로 덮어쓰므로, 전체 RIS가 있을 때 실행을 거부하는 조건을 넣었다.
- 공개 보충자료(`output/public_supplementary_repo/`)는 `261126_public_supp_package/run_build_package.py`의 자료 경로 2개, 코드 폴더 1개, 안내문 1행을 고친 뒤 다시 만들었다. 이전 묶음과 달라진 것은 동물실험 항목(A5)의 자료·문서·코드와 안내문, 파일 목록뿐이다.

```bash
python3 code/scripts/261127_figure4_seven_experiments/make_supp_table_seven.py
```

```bash
python3 code/scripts/261127_figure4_seven_experiments/check_manuscript_numbers.py
```
