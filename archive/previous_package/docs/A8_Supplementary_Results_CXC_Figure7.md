---
title: "복방혈전통 전혈 점도와 RCEI 비교 보충표"
tags: [paper, supplementary, mean-variance]
status: draft
date-created: 2026-10-29
date-modified: 2026-11-25
---

> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 복방혈전통 전혈 점도와 RCEI 비교 보충표

보충 표의 번호는 논문 전체 보충자료를 편집할 때 정한다.

| 배합 또는 대조군 | 전혈 점도 평균 (mPa·s) | 전혈 점도 표본 variance ((mPa·s)²) | RCEI 평균 | RCEI 표본 variance |
|---|---:|---:|---:|---:|
| 정상군 | 4.78 | — | 4.87 | — |
| 모델군 | 5.32 | — | 3.69 | — |
| S2 | 4.90 | 0.0900 | 4.25 | 0.0784 |
| S5 | 4.92 | 0.0289 | 4.62 | 0.0576 |
| S3 | 4.95 | 0.0064 | 3.67 | 0.0144 |

**보충 표.** S2·S5·S3의 전혈 점도와 적혈구 전기영동지수(RCEI) 평균 및 동물 간 표본 variance. 전혈 점도는 전단률 150 s⁻¹에서 측정했다. 정상군과 모델군의 평균은 반응 방향을 살피기 위한 비교값이며, 대조군의 variance는 이 표에 제시하지 않았다. 각 군은 쥐 10마리이며 variance는 원표 SD의 제곱이다. 두 지표는 같은 실험의 같은 동물군에서 얻은 서로 다른 측정값이다. 이 표의 전혈 점도와 RCEI는 각각 본문 Figure 8a와 d의 동일 관측이다. 개별 동물의 지표 간 대응은 확인되지 않았다.

**선택에서 읽을 관계.** 전혈 점도의 평균만 평가하면 S2가 선택되지만, variance의 평가 비중에 따라 S5·S3가 선택된다. 표에 제시한 세 배합 중 S3의 두 지표 variance가 가장 작다는 관측과 RCEI 평균이 모델군에 가깝다는 관측을 함께 읽어야 한다. S5는 점도 평균이 S2와 가깝고 점도 variance는 작으면서 RCEI 평균은 S3보다 높아, 두 지표를 함께 고려할 비교 후보를 구체화한다. 지표별 우선순위·허용 평균 손실은 정하지 않았으며 선택 계산은 점도만 사용했다. 평균 제약을 도입해도 각 반응의 효과 조건이 별도로 필요하다(결과의 선택 논증).

자료: Liu 등 원문 보충 Table S1 및 기존 평균·variance 결과. 본문 결과와 Figure 8은 평균과 variance에 따른 배합 선택에 있다. RCEI 구체적 계산식은 원문에서 확인되지 않았다.

## 다중 비교 범위를 반영한 Bonferroni 동시 구간 대조

본문 Figure 7(§3.5.2–§3.5.3)에 제시한 95% 구간은 선택한 단일 배합 대비의 추정 폭을 나타내는 개별 구간이다. Compound Xueshuantong capsule(CXC)의 배합 9개(가능한 쌍 36개)와 지표 11개를 모두 탐색한 범위를 포괄하도록, mean 차이와 sample variance 비 두 추정량을 합한 792개($36\times11\times2$)에 대해 유의수준 $0.05/792$의 양측 Bonferroni 동시 구간을 산출하여 대조하였다. 기존 독립 normal distribution 가정과 group당 $n=10$을 유지하였으며, mean 차이는 Welch 근사 구간, variance 비는 F 구간을 사용하였다.

| 지표·대비 | 추정량 | 점추정 | 개별 95% 구간 | Bonferroni 동시 95% 구간 ($k=792$) |
|---|---|---:|---|---|
| WBV (150 s⁻¹), S3 / S2 | sample variance 비 | 0.0711 | [0.0177, 0.2863] | [0.0030, 1.6886] |
| WBV (150 s⁻¹), S3 − S2 | mean 차이 (mPa·s) | +0.0500 | [−0.1680, +0.2680] | [−0.5854, +0.6854] |
| RCEI, S3 − S5 | mean 차이 | −0.9500 | [−1.1330, −0.7670] | [−1.4374, −0.4626] |
| RCEI, S3 / S5 | sample variance 비 | 0.2500 | [0.0621, 1.0065] | [0.0105, 5.9365] |

Bonferroni 보정은 점추정과 $\lambda$별 관측 선택 경계($\lambda=0.3273, 1.333$)를 바꾸지 않는다. WBV (150 s⁻¹) S3/S2 variance 비의 동시 구간 상한은 1.6886으로 1을 포함하는 반면, RCEI S3−S5 mean 차이는 전체 추정량 792개를 보정한 동시 구간([−1.4374, −0.4626])에서도 0을 포함하지 않는다.
