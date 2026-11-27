---
title: "Figure 4d–j 보충자료: 본초 추가 실험 7건의 비교 전체와 n 점검"
tags: [paper, supplementary, herb-addition, figure6]
status: draft
date-created: 2026-11-12
date-modified: 2026-11-27
---

> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Figure 4d–j 보충자료: 본초 추가 실험 7건의 비교 전체와 n 점검

본문 Figure 4(d–j)의 점 303개를 한 행씩 기재한 표다. 그림 파일은 `obsidian/99_Assets/figures/manuscript_261127_seven_experiments/figure_4_rows_2_2_3.png`(코드 `code/scripts/261127_figure4_seven_experiments/figure4_rows_2_2_3.py`), 이 표의 코드는 `code/scripts/261127_figure4_seven_experiments/make_supp_table_seven.py` 다. 점의 x·R·공유 group 번호는 그림 코드(`run_main_overview.prepare`)의 값을 그대로 사용했고, 그림 자료와 행마다 일치함을 코드에서 단언했다(기존 실험 6건의 263개는 `fig6_main_v15_plot_data.csv`, 신기환 실험의 40개는 `code/scripts/261127_figure4_seven_experiments/tables/shenqi_rows.csv`). 기존 실험 6건의 263개 행은 2026년 11월 12일 판 표(`results/final/261112_fig6_cnki_supp/fig6_all_comparisons.csv`)와 모든 열의 값이 같고, 패널 문자와 식별자만 Figure 4 의 패널(d–j)에 맞췄다. 원고의 보충 번호는 SM6(탐색·포함 기준과 점검 방법), ST2(ST2a 동물 수, ST2b n 점검, ST2c 방향 대조), SD1(비교 303개), SD2(지표 91개 방향 대조)다.

SD1 · 303개 비교 전체 CSV

## 탐색과 포함 기준

CNKI 에서 2026년 11월 11일 주제 검색 15개를 수행했다(검색어·건수·읽은 쪽 수는 `results/runs/2611/261111_cnki_cui_like/search_log.csv`). 결과 목록에서 세포·체외·종설·공정 제목을 제외해 제목 후보 40편(`title_candidates.csv`)과 초록 확인 10편(`abstract_screen.csv`)을 정하고, 7편의 전문을 확인했다. 같은 표에 같은 A 용량의 A·A+B 와 정상 group·model group 이 함께 있는 비교를 문헌마다 산출했다.

포함 기준은 실험 설계의 조건이다. 같은 A 용량의 A group 과 A+B group, 정상 group, model group 의 mean 과 SD 가 원문의 같은 표에 있는 문헌을 포함했고, 전문을 확인한 7편이 모두 해당했다. Liu Ye 2014 와 Liu Qian 2017 학위논문은 같은 실험을 보고해 한 실험으로 집계했고, Jin 2017 학위논문은 rats 실험과 mice 실험을 보고해 실험은 7건이다.

## 실험별 요약

**ST2a. 실험별 동물 수와 비교 수.** 비교 하나는 같은 A 용량의 A 대 A+B 비교 한 쌍의 한 지표다. 같은 패널의 비교는 같은 group 과 동물을 공유하므로 독립 실험이 아니다. 회색 칸은 개선 방향의 mean 이동(x>0)과 R<1 이 함께 나타난 비교다. 개선 방향은 model group mean 에서 정상 group mean 쪽이며, 신기환 실험의 혈청 alkaline phosphatase 는 원저자가 개선으로 기재한 방향(증가)이다(아래 방향 대조 절).

| 패널 | 원문 | 동물 수와 배정 | 표의 n | A 대 A+B × 지표 | 비교 | 회색 칸 |
|---|---|---|---|---|---:|---:|
| d | Li Lei 2014 학위논문, 표5-1·5-2·6-3·6-4 | rats 80마리, 10 group × 8마리(6.2.1절) | 8 | 9 × 9 | 81 | 28 |
| e | Yan 2017, 표2–3 | rats 224마리, 28 group × 8마리(1.1절) | 8 | 6 × 10 | 60 | 31 |
| f | Liu Ye 2014·Liu Qian 2017 학위논문(같은 실험) | rats 86마리 = 정상 11 + 5 group × 15. 사망·model 제작 실패를 제외한 생존 group별 11마리(Liu Qian 2.5절, `lq.txt:392-412`) | 11(Liu Ye 표8·9 는 3) | 2 × 20 | 40 | 14 |
| g | Li Shengzhi 2004 학위논문, 표1–7 | rats 50마리, 5 group × 10마리(2.1.2절, `cnki_LiShengzhi2004_Shenqiwan_thesis.txt:1342`) | 정상·六味 group 10, 桂附 group 9, model group 10(표6 은 9), 肾气 group 9(표6 은 10) | 2 × 20 | 40 | 13 |
| h | Nie 2022 학위논문, 표2–5·7·9·11 | rats 70마리. sham 10, model 제작에 성공한 52마리를 model 12·투여 group 각 10 으로 배정. 사망 sham 1, 나머지 group 각 3(2.2·2.4절, `nie.txt:524-558`). 생존 sham 9·model 9·투여 group 7 | 7(sham 9), 표7 10, 표9 4, 표11 8 | 2 × 15 | 30 | 13 |
| i | Jin 2017 학위논문, 표2-1-1 | rats 28 group × 8마리(2.2절) | 8 | 4 × 9 | 36 | 7 |
| j | Jin 2017 학위논문, 표2-2-1 | mice 208마리, 26 group × 8마리(2.2절) | 8 | 2 × 8 | 16 | 4 |

d, e, g, i, j 의 저자는 사망·제외를 동물 수 절에 기재하지 않았다.

## 표의 n 과 원문 P 의 대조

저자가 요인 ANOVA 의 P 를 숫자로 인쇄한 표(f, h)에서, mean·SD 와 n 으로 2×2 ANOVA 의 P 를 다시 계산해 원문 P 를 재현하는 n 을 산출했다. mean·SD 를 인쇄 자리 반올림 폭 안에서 4,000회 무작위 추출해 원문 P 와 소수 셋째 자리까지 같은 경우가 있으면 '재현'으로 판정했다. d, e, i, j 는 유의성 기호만 인쇄되어 이 대조를 할 수 없고, 표의 n 은 배정 수와 같다. g 의 저자도 표2–7 에는 유의성 기호만 인쇄했다. g 의 표1(대퇴골 골밀도)은 저자가 SAS 의 ANOVA 출력을 원문에 수록해(`cnki_LiShengzhi2004_Shenqiwan_thesis.txt:1805-1880`, 쪽 이미지 p-48, p-49) 출력의 통계량을 대조했다. 관측 수 38, 오차 자유도 34, 전체 mean, 오차 제곱합, 모델 제곱합은 표1 의 mean·SD 와 표의 n(model 10, 六味 10, 桂附 9, 肾气 9)에서 재현된다. 요인별 제곱합 3개는 표1 의 mean 에서 재현되지 않았고, group 4개의 n 배정 146가지 중 재현하는 배정이 없다(`code/scripts/261127_figure4_seven_experiments/tables/shenqi_n_from_anova.csv`). 점의 좌표는 mean 과 SD 로만 산출하므로 아래 결과로 바뀌는 점은 없다.

**ST2b. 표 제목의 n 과 원문 P 를 재현하는 n 이 다르거나, 표의 n 이 생존 수를 초과하는 표.**

| 패널 | 원문 표 | 지표 | 표 제목의 n | 생존 수 | 원문 P 를 재현하는 n | 원문 위치와 비고 |
|---|---|---|---:|---|---|---|
| h | Nie 표7 | CD68, iNOS(면역조직화학 반정량) | 10 | sham 9, model 9, 투여 group 7 | 8–12, 7–12 | `nie.txt:1207`. 분석 단위(동물·절편·시야)를 저자는 기재하지 않았다. |
| h | Nie 표11 | OPN mRNA, TGF-β1 mRNA | 8 | 투여 group 7 | 7–8, 7 | `nie.txt:1299`. 저자는 rats 한 마리당 오른쪽 신장 하나만 적출했다(2.5절, `nie.txt:559-566`). |
| f | Liu Qian 표7·표8 | AdipoR1, AMPK, GLUT-4, p38 MAPK, PPARα mRNA | 11 | 11 | 3(AMPK 는 재현하는 n 없음, 가장 가까운 n 5) | `lq.txt:658`, `lq.txt:701`. 같은 실험의 Liu Ye 간 mRNA 표8 은 제목 n=3 이다(`ly.txt:854`). |
| f | Liu Ye 표2 | CHO, TG | 11 | 11 | CHO 없음(가장 가까운 n 8), TG 8 | `ly.txt:654`, P 는 표3(`ly.txt:691`). 저자는 제외 사유를 기재하지 않았다. |

그 밖에 P 가 인쇄된 표는 표 제목의 n 에서 원문 P 를 재현했다. Nie 표5 7, 표9 4, Liu Ye 표1·표4 11, 표6 IL-15 11–12, Liu Qian 표6 InsR 6–15·TNF-α 3–15. Liu Ye 표6 IL-12 는 재현하는 n 이 없다. 표별 계산은 `results/runs/2611/261111_cnki_fig6/n_check/liu2014_2017/n_from_anova_p.csv`, `results/runs/2611/261111_cnki_fig6/nie_n_explained/n_from_anova_p.csv` 다.

## 가로축 방향과 원저자 방향의 대조

**ST2c.** 가로축의 양의 방향은 같은 표에서 정상 group mean 이 model group mean 보다 크면 증가, 작으면 감소다. 지표 91개(실험·표·지표 조합)마다 원저의 결과·고찰·결론 절에서 원저자가 개선으로 기재한 방향을 대조했다. 원저자 방향이 같은 지표가 87개, 반대인 지표가 1개(Li Shengzhi 표3 혈청 alkaline phosphatase), 원저자가 방향을 기재하지 않은 지표가 3개(Jin 표2-1-1 고전단 환원 점도, Li Shengzhi 표3 혈청 칼슘·혈청 인)다(SD2, `results/final/261127_seven_experiments_supp/endpoint_direction_check.csv`, 원문 행 번호 포함). 반대인 1개는 원저자 방향을 가로축의 양의 방향으로 사용했다.

근거가 간접적이거나, 원문 안에서 서술이 어긋나거나, 방향이 반대이거나 미기재인 지표는 다음 항목 10개, 지표 22개다.
- Yan 표2·표3 의 10개 지표: 원저자는 model 의 변화와 약의 改善 을 따로 기재했고, 약이 지표를 올리거나 내렸다는 낱말은 기재하지 않았다(`cnki_Yan2017_TaorenDahuang_RSM.txt:275-300`). 패널 e 의 회색 칸 31개는 모두 이 지표의 비교다.
- Li Lei 표6-4 간 병변 점수: 원저자는 손상 정도 완화로 기재했다. 점수는 손상 정도의 가중 합이다(`cnki_LiLei2014_Zhizibaipi_thesis.txt:3238`, `:3569`). 회색 칸 4개(d73, d75, d79, d80).
- Liu Ye 표4 adiponectin: 약의 작용이 없다고 기재했고, model 이 정상보다 낮다는 서술과 올리는 작용을 찾지 못했다는 서술만 있다(`cnki_LiuYe2014_HuangqiGegen_thesis.txt:1132`).
- Liu Ye 표4 leptin: 결과·고찰은 黄芪·葛根 이 LEP 을 提升 하고 改善 한다고 기재했고(`:124`, `:1126-1127`, `:1134`), 표4 의 약 group 은 모두 model 보다 높다. 결론 문장만 降低 로 기재해 표와 맞지 않는다(`:156`, `:1207`, `:1226`). 원저자 방향은 증가로 판정했다. 회색 칸 1개(f13).
- Liu Ye 표4 GLUT4: 결과는 提升 이고, 고찰 한 곳이 下调 로 기재했다(`:1129-1130`).
- Jin 표2-1-1 고전단 환원 점도(WBRVH): 원저자 방향 미기재. 본문은 WBRV 로만 기재했으나(`cnki_Jin2017_DangguiHonghua_thesis.txt:2214-2239`), 쪽 이미지(표2-1-1, p-050)에서 본문이 WBRV 를 낮춘다고 기재한 8개 group 은 모두 저전단(WBRVL) 열에만 유의 표시가 있고 고전단 열에는 어느 group 에도 없다. model 상승 목록(`:2214`)도 저전단만 기재했다. 따라서 본문의 WBRV 는 저전단이다. 고전단은 model 과 정상의 차이도 작다(gap 이 두 group 의 pooled SD 보다 작음). 회색 칸 1개(i30).
- Li Shengzhi 표3 혈청 alkaline phosphatase: 정상 group 104.1, model group 130.5 U/L 로 정상 group 방향은 감소다. 원저자는 retinoic acid model 이 파골세포를 활성화하고 조골세포는 억제하지 않는다고 기재했고(`cnki_LiShengzhi2004_Shenqiwan_thesis.txt:2205-2207`), 肾气 group 과 六味 group 의 증가를 조골세포 활성의 자극으로 해석했다(`:1905-1906`, `:2396-2398`). model 이 이 지표를 낮추지 않았으므로 정상 group 쪽 이동을 개선으로 볼 근거가 없어 원저자 방향(증가)을 사용했다. 회색 칸 2개(g11, g12).
- Li Shengzhi 표3 혈청 칼슘·혈청 인: 원저자 방향 미기재. 원저자는 두 지표를 개선된 지표에서 제외했다(`:1904-1905`, `:1908`, `:1916`). 혈청 칼슘은 정상 group 2.83, model group 2.84 mmol/L 로 차이가 0.01 이어서 두 비교의 x 가 −12 와 −16 이다(g07, g08). Figure 4g 는 두 점을 가로축 범위 밖의 삼각형으로 표시했다.
- Li Shengzhi 표5 최대 하중·탄성 계수·최대 처짐: 원저자는 올리거나 내렸다는 낱말 없이 改善 으로 기재했다(`:1972-1973`). 표5 에서 model group 은 정상 group 보다 낮고 肾气 group 과 六味 group 은 model group 보다 높다. 회색 칸 1개(g21).
- Li Shengzhi 표6 골소주 형성 표면(TFS): 결과는 감소로 기재했고(`:1985-1987`) 표6 도 model group 13.52, 肾气 group 8.31 이다. 고찰 한 곳이 增高 로 기재해 표와 맞지 않는다(`:2398-2399`). 원저자 방향은 감소로 판정했다. 회색 칸 1개(g30).

## SD1 의 열

- 식별: `comparison_id`(Figure 4 의 패널 문자 + 패널 안 순번), `panel`, `comparison_id_261112`(2026년 11월 12일 판 표의 식별자, 신기환 실험의 행은 빈칸), `experiment`, `source_text`(원문 추출 텍스트 파일), `table`, `endpoint_printed`(원문 지표명), `endpoint`, `unit`.
- 비교: `group_A`, `A_dose`, `group_AB`, `AB_dose`, `dose_unit`, `B_added`, `shared_AB_id`(같은 A+B group 이 두 비교 이상에 쓰인 경우의 번호).
- 원표 값: A·A+B·정상 group·model group 각각의 `mean`, `sd`, `n`, `line`(원문 추출 텍스트의 행 번호). `image_corrected` 는 텍스트 추출이 소수점을 쌍점으로 옮긴 값을 쪽 이미지로 보정한 칸이다. 보정표(`results/runs/2611/261111_cnki_cui_like/transcribe/ocr_check_261111.csv`)의 5칸 중 그림에 쓰인 것은 Yan 표3 TT 와 Nie 표3 8주 FBG 의 2칸이고, 3개 행(e52, h07, h08)에 기재했다.
- 그림 값: `gap_normal_minus_model`, `mean_diff_AB_minus_A`, `x_shift_over_gap`(= mean 차이 ÷ gap), `x_improvement`(그림의 x. 개선 방향이 양수이며, `x_direction_source` 가 author 인 2개 행에서만 `x_shift_over_gap` 과 부호가 반대다), `x_direction_source`(개선 방향의 출처, normal-model 또는 author), `variance_ratio_R`(= SD_AB² / SD_A²), `grey_region`(`x_improvement`>0 이고 R<1).
- 점검(`results/runs/2611/261111_cnki_fig6/point_audit/point_flags.csv`, 신기환 실험은 `code/scripts/261127_figure4_seven_experiments/tables/shenqi_point_flags.csv`): `R_low_rounding`·`R_high_rounding`(SD 마지막 자리 ±0.5 의 R 범위), `flag_rounding_span_gt4`(범위가 4배 초과, 20개), `flag_grey_touches_R1`(회색 칸 점의 범위 상한이 R=1, 4개), `flag_mean_sign_within_rounding`(mean 반올림 폭 안에서 x 의 부호가 바뀔 수 있음, 11개), `flag_extreme_cv`·`extreme_cv_groups`(한 group 의 CV 가 같은 지표 전 group 중앙값의 3배 초과 또는 1/3 미만, 19개). 신기환 실험의 40개 행은 표식 4개가 모두 0 이다.
- n: `n_unit_stated`(0 = 분석 단위 미기재, Nie 표7·표11), `n_reproducing_printed_P`, `n_note`.
- 원저자 방향: `author_direction`(원저자가 개선으로 기재한 방향, up·down·not stated; 비교 303개 중 down 212, up 83, not stated 8), `direction_note`(위 대조 절의 간접 근거·서술 불일치와 원문 행 번호). 지표 단위 대조표 `results/final/261127_seven_experiments_supp/endpoint_direction_check.csv` 를 결합했다. 대조표의 `x_direction_used` 와 `x_direction_source` 는 가로축에 사용한 방향과 출처다.

