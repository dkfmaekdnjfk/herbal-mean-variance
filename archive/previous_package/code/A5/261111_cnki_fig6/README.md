> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# CNKI 새 후보의 Figure 6 규격 그림 (261111b, 검토용)

원고 Figure 6(`results/final/261031_cui_target_regions/cui_all_additions.png`, 코드 `../261031_cui_target_regions/`)의 규격으로
새 후보 4편(5문서)의 A 대 A+B 비교를 논문·실험별로 그린다. 사용자 검토 전 초안이다.

실행: `/tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/run_figure.py`
입력: `results/runs/2611/261111_cnki_cui_like/cnki_run/effects.csv` (투여 전 측정·PK 제외)
출력: `results/runs/2611/261111_cnki_fig6/` — 쪽마다 PNG 300 dpi·PDF·SVG, 묶음 `fig6_cnki_all_review.pdf`(11쪽),
논문별 `*_plot_data.csv`·`*_plotted_points.json`·`*_shared_groups.csv`, `metadata.json`.

## 그대로 지킨 것
- 쪽 183×230 mm, 패널 위치·크기, 글씨 크기(8–12 pt), 기호 지름 4.3 pt·테 1.0 pt, 선 굵기, 색 토큰, 회색 영역 색 #EAEAEA·alpha .8, 점선 기준선.
- x = mean(A+B) − mean(A) 원 단위, y = s²(A+B)/s²(A) 로그 눈금, 눈금 1/16·1/4·1·4·16. 원표 s 를 SD 로 읽음.
- 비교 전부를 그림(회색 칸만 고르지 않음). 같은 A군 = 같은 기호, 두 번 이상 쓰인 A+B군 = G 표식과 h 패널.
- 점 이름표 자리 찾기(place_labels)는 원본 그대로이며 자료 위치를 옮기지 않는다. 모든 점의 좌표를 plotted_points.json 에 남기고 행 수를 단언한다.

## 사용자 결정(261111b)
- 지표가 7개를 넘으면 같은 쪽을 여러 장으로 나눈다(쪽마다 a–g + h).
- 세로축 범위 밖 점이 있는 논문만 그 논문 전체의 범위를 넓힌다(황기×갈근, 도인–대황, 당귀–홍화 쥐). 눈금은 같다.

## 자료 때문에 Cui 와 달라진 것(검토 대상)
1. **회색 영역 방향**: Cui 는 원저자가 개선으로 평가한 방향. 여기서는 같은 표의 정상군−모델군 방향(effects.csv `fav_sign`). 바닥글에 적었다.
2. **A군 기호**: Cui 원리(본초 = 색·모양, 낮은 용량 = 빈 기호, 높은 용량 = 채운 기호)를 따르고,
   - 용량이 하나뿐인 A군은 채운 기호.
   - 도인 A군은 용량이 셋(0.16·0.32·1.6)이라 중간 용량은 아래 반만 채움.
   - 치자백피탕은 A군이 여섯(단미 셋 + 두 味 셋)이라 _figstyle 의 Okabe–Ito 색·모양(녹색 사각, 주황 마름모, 분홍 오각, 하늘 육각)을 더 씀.
3. **가로축 범위**: Cui 는 지표마다 손으로 정했다. 여기서는 0 과 모든 점을 넣고 폭의 8% 여백.
4. **맨 위 문구**: 증가가 개선인 지표가 1–2개면 Cui 처럼 이름을 적고, 3개 이상이면(황기×갈근, 당귀–홍화 생쥐) 한 줄을 넘어서 패널 제목에 ↑ 를 붙이고 「panels marked ↑」로 적었다.
5. **h 패널**: Cui 는 모든 공유군이 두 번 비교라 「compared twice」. 치자백피탕 전방군은 세 번이라 「compared more than once」, 셋째 비교 A군은 아랫줄로 넘김. 공유군이 없는 당귀–홍화 생쥐는 「No A+B group is compared more than once.」
6. **용량 표기**: 당귀–홍화는 원문이 임상 등효량 배수(1× = 当归 10 g·红花 8 g)로 적어 g/kg 대신 배수로 둔다. 다른 논문은 Cui 처럼 g/kg/day.
7. **제목·단위**: 원문 지표를 영어로 옮김. 단위가 인쇄되지 않은 金益 쥐 WBRVH·WBRVL 은 「unit not printed」. 金益 생쥐 단위는 방법 절(ft:2758-2763). 황기×갈근의 간 지표는 바닥글에 「liver」로 묶고 제목에서 뺐다. LQ = 刘倩 2017 표.

## 지표 순서
원표 인쇄 열 순서(金益 쥐 `pages_hi/jin_p50-050.png`, 생쥐 `pages/…/p-058.png` 머리줄, 나머지는 표 제목·전사표 순서).

## 점별 점검 (`audit_points.py`, 261111b)
실행: `python3 -I code/scripts/261111_cnki_fig6/audit_points.py` → `results/runs/2611/261111_cnki_fig6/point_audit/`
- 반올림: 인쇄 산포의 마지막 자리 ±0.5 칸으로 분산비 가능 구간 [lo, hi]. hi/lo > 4(눈금 한 칸)이면 표시. 회색 칸 점은 hi > 1 이면 따로 셈.
- 단일 칸 극단: A 또는 A+B 군의 변동계수가 같은 표·지표 전 군 중앙값의 3배 초과 또는 1/3 미만(산포 0 포함).
- 기준은 결과를 보기 전에 정했다. 결과는 `set_summary.csv`, 점별은 `point_flags.csv`.
- (261111b 23:00, 외부 검토 [[Review 261111 Figure 6 본문 배치와 가로축]] §2.2 반영) 상한이 정확히 1 인 경계 접촉을 허용오차 1e-9 로 `gray_touch_boundary` 에 따로 센다(회색 4개: CD68·PT·FIB·C3). 이 구간은 SD 반올림만 다루므로, 평균 반올림이 가로축 부호에 닿는지(|평균 차이| ≤ 두 평균 반 칸 합)를 `mean_sign_by_rounding` 으로 더했다(전체 11개, 회색 1개 C3).

## 본문 판 가로축 후보 비교 (`compare_xaxis.py`, 261111b)
실행: `python3 -I code/scripts/261111_cnki_fig6/compare_xaxis.py results/runs/2611 > results/runs/2611/261111_cnki_fig6/xaxis_compare/xaxis_compare.txt`
평균비 로그(`lnRR_fav`)와 (A+B 평균 − A 평균) × 유리한 방향 부호 ÷ |정상군 평균 − 모델군 평균| 을 비교한다. 출력의 「회복비」는 후자의 계산용 이름일 뿐이며, 이 값은 손상을 되돌린 비율이 아니다(정상군 평균을 지나 더 멀어져도 양수, 검토 §2.1). 묶음은 실험·표·지표, 순위상관 동률은 평균 순위.

## 금작근 추가 (261111b)
CNKI 후보를 「회색 영역에 분산비 ≤ ½ 점이 있는 논문 전부」로 맞추려고 聂浩坤 2022 금작근×신소통락방(당귀–홍화와 같은 4칸)을 더했다.
A = 金雀根 3.1(A1B0)·去金雀根方 12.2(A0B1), A+B = 全方 15.3 g/kg(ft:640-641). 지표 15개, 3쪽. 묶음 PDF 는 14쪽.
신뢰성 점검: `run_paper_credibility_cnki.py` KEYS 에 더함, 모델군 이름 A0B0 을 `credibility_compare_cnki.py` 에서 모델군으로 인식.

## 본문 판 시안 (`run_main_overview.py`, 261111b 23:20경)
실행: `/tmp/cui_figure_overview_env/bin/python code/scripts/261111_cnki_fig6/run_main_overview.py` → `results/runs/2611/261111_cnki_fig6/main_overview/`(PNG·PDF·SVG, 점별 CSV·JSON, metadata).
검토 [[Review 261111 Figure 6 본문 배치와 가로축]] §3–4 를 따름(사용자 「검토 권고대로 넣어서」): 한 쪽 183×247 mm, 실험별 패널 6개(a 도인–대황, b 치자백피탕, c 황기×갈근, d 금작근, e·f 당귀–홍화 쥐·생쥐).
- x = (A+B 평균 − A 평균)/(정상군 평균 − 모델군 평균), 같은 표. 정상 쪽 이동이지 회복률이 아니다. 회색 = x > 0 이고 y < 1.
- 축 범위는 패널마다(23:30경 사용자 「세로 범위가 너무 짧은데… 비좁아 보여」, 「figure6에는 패널별로 범위가 달랐잖아」). 검토 §4.2 의 「모든 패널 x −1.2–1.2, y 1/256–128」을 버렸다.
  y 는 14쪽 판 규칙(기본 .045–22 = 원래 Figure 6, 밖의 점이 있는 패널만 넓힘): 도인–대황·황기×갈근·당귀–홍화 쥐·금작근(아주 조금) 넓힘. x 는 0 과 모든 점 + 폭 8% 여백.
- 색: 데이터 시각화 스킬 `references/palette.md` categorical 앞 세 칸(#2a78d6, #eb6834, #1baf7a; `validate_palette.js --pairs all` 통과, 산점도 상한 세 칸; 사용자 「색상은 피규어 스킬에서 지정하는 것들을 써」). 바탕·글자·축·회색도 같은 파일의 light 토큰.
- 색 = 더한 본초 B(검토는 「색 = A 조성」). 두 본초 실험에서는 같은 뜻이고, A 조성이 여섯인 치자백피탕은 B 가 셋이라 세 칸 안에 들게 했다. 채움 = A 용량, 모양 = A+B 군(패널 안에서만).
- 점검 표식: 원 테 = SD 반올림 범위 4배 초과, 사각 테 = 한 군만 튀는 CV, 오른쪽 위 점 = n 단위 미기재(금작근 表7·表11). 이름표는 회색 영역의 점검 걸린 점과 같은 좌표 개수(×2)만.

## 읽는 법 HTML과 본문 시안 3–5판 (261112, 23:40경–00:23)
- `explain_overview.py`: 2판을 15단계로 설명하는 HTML(왼쪽 그림 + 빨간 상자, 오른쪽 번호 설명). `run_main_overview.main()` 을 다시 실행해 픽셀 좌표를 읽고, 저장 PNG 와 픽셀 동일을 단언. 출력 `main_overview/fig6_main_overview_draft_explained.html`.
- `run_main_v3.py`: 사용자 「질문을 던지는 부분이 전혀 잡혀 있지 않다」 → dataviz 절차로 처음부터. a = 질문 패널(모식 + 네 칸 열쇠), b–g = 실험별, 색 = 더한 본초(실험 안 본초 순서, 당귀·홍화 두 패널 같은 색), 채움·모양·점검 테·약어 없음, 네 칸 비교 수는 그림 밖 2×2.
- `run_main_v4.py`(v3 복사): 사용자 「임의의 색상 토큰」 → `_figstyle` 토큰(점 C_OKABE_BLUE·C_OKABE_VERM·C_GREEN, 흰 바탕 `--pairs all` 다섯 검사 PASS; 원래 C_BLUE #25498A 는 밝기 FAIL), 회색 칸 `selectivity_region #EAEAEA`, 기준선 `C_REPORT_IDENTITY` 점선(FIGURE_STYLE.md). 출처·비교 수는 `_caption.md` 로.
- `run_main_v5.py`(v4 복사): 기존 Figure 6 과 같은 크기(10/9/12 pt, 축선 1.2, 기준선 1.1, 점 4.3; `261031_cui_target_regions/run_figure.py:29-30,95,175`). 범례 「X added」. 출력 `main_v5/`(+ `compare_current_vs_v5.png`).
- 남은 결정: 반올림 표식(속 빈 원)·공유 군 표시를 본문에 둘지(검토 §2.3). → [[EXP 261112 Figure 6 질문 패널과 원고 그림 체계로 다시 그리기]]

## 본문 시안 6–10판 (261112c, 09:15경–09:42)
- `run_main_v6.py`(v5 복사): 사용자 「파란색은 원래 figure6 색이 좋아 보인다」·「빨간색도 기존 걸로」 → 점 색 `_figstyle.C_BLUE #25498A`·`C_VERM #CA402A`·`C_GREEN`(기존 Figure 6 토큰; `--pairs all` 밝기 띠만 FAIL, 색각 ΔE 9.0 PASS).
- `run_main_v7.py`(v6 복사): 검토 §2.3 권고 반영 시도 — 회색 칸 점검 점 5개 속 빈 원, 상자 위 「N contrasts / M outcomes」. 사용자 「핵심이 아닐 듯」으로 점검 표식은 8판에서 뺌.
- `run_main_v8.py`(v7 복사): 채움 = A 용량(기존 Figure 6 규칙; f·g 낮음 빈 원), 상자 위 n(effects.csv nA·nAB 범위).
- `run_main_v9.py`(v8 복사): b 도인 세 용량 빈 원·아래 반 채운 원·채운 원(`data.SETS` A 셋째 칸), 반 채운 원은 고리 두른 빈 원 위에 겹침, 점 테두리 1.0 pt(기존 `MARKER_EDGE_PT`).
- `run_main_v10.py`(v9 복사): 네 칸 상자를 더한 본초마다 하나씩(머리에 색 점), 패널 폭 0.23. 9판과 사용자 선택 대기. → [[EXP 261112c Figure 6 시안 기존 그림의 색과 부호로 되돌리기]]

## 본문 시안 11–15판과 금작근 n 확인 (261112e, 09:45경–10:31)
- `run_main_v11.py`(v10 복사): 상자 머리 색 점 삭제, 상자 테두리 = 본초 색 1.8 pt, 폭 0.053(c 세 상자가 오른쪽 끝에 닿는 최대). 사용자 「여백이 엄청 크다」.
- `run_main_v12.py`(v11 복사): 상자 높이·위치·위 글자 위치를 9판 값으로(`run_main_v9.py:325,329`), 위 글자가 산점도를 덮지 않는다는 단언.
- `run_main_v13.py`(v12 복사): 상자 묶음을 산점도 오른쪽 끝과 열 오른쪽 끝 사이 가운데로.
- `run_main_v14.py`(v13 복사): n 을 「3 or 11」로 나열(관례 예시를 찾지 못해 15판에서 되돌림).
- `run_main_v15.py`(v14 복사): 그림은 n 범위, 캡션 `N_DETAIL` 에 패널별 「표에 적힌 n」(해석 없이). 현재 판.
- `explain_nie_n.py`: 금작근(聂浩坤 2022) 쥐 수 변천 표 + 원문 발췌 ⓪–⑧(군별 색 상자, 직역)와 출발 수 근거 카드. 출력 `nie_n_explained/nie_animal_counts.html`.
- `check_nie_n_from_p.py`: 표6·8·10·12 요인 분산분석 P 를 평균·SD·n 으로 다시 계산해 원문 P 를 재현하는 n 을 찾음(반올림 흔들기 4,000번). 표5 = 7, 표9 = 4 로 방법 확인, 표7 = 8–12(7 불가), 표11 = 7(8 불가), 모델군 = 7(9 불가). 출력 `nie_n_explained/n_from_anova_p.csv`. → [[EXP 261112e Figure 6 상자 배치와 금작근 실험의 n 확인]]
