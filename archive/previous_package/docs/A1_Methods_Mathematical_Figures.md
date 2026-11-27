---
title: "Figure 1·2·6·7의 공통 비교와 그림별 변수 정의"
tags: [paper, methods, mathematical-modeling, notation]
status: draft
date-created: 2026-10-30
date-modified: 2026-11-12
---

> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 수학 도판의 공통 비교와 그림별 정의

## 261112 통합 원고 Figure 2의 추가 전후 비교

이 절은 현재 통합 원고의 Figure 2에 해당한다. 아래의 기존 비교표·기하학 설명에서 Figure 1·6·7은 261031 당시 번호이며, 당시 Figure 2는 현재 SF6로 표기한다. 현재 Figure 3·4는 당시 Figure 6·7에 대응한다.

독립인 $X,Z\sim\mathrm{Unif}[-\sqrt3,\sqrt3]$에서 기존 response는 $F_0=0.4+0.1X$다. A량을 유지하고 단위 B량을 추가한 response는 $F_1=0.6+0.05X+0.05Z$ 또는 $F_1=0.6+0.05X+0.10Z$다. distribution과 투여량을 유지하고 Z의 전달 계수만 변경한다. 추가 변화 $\Delta=F_1-F_0$의 variance는 각각 0.005와 0.0125이고, $\operatorname{Cov}(F_0,\Delta)=-0.005$는 동일하다. 기존 variance 0.01에 추가 변화의 variance와 covariance의 2배를 더하면 최종 variance 0.005와 0.0125가 된다.

패널 a는 정확한 mean ±1 SD이고, 패널 b는 $F_0$를 고정했을 때 Δ의 전체 범위다. 패널 b의 조건부 mean은 $0.4-0.5F_0$이고, 그 위아래 범위는 작은 설정에서 $0.05\sqrt3$, 큰 설정에서 $0.10\sqrt3$이다. F₀와 조건부 Δ는 각각 표시된 구간에서 uniform distribution이다. 패널 c는 $\operatorname{Var}(\Delta)$, $2\operatorname{Cov}(F_0,\Delta)$와 그 합을 기존 variance로 나누며, 마지막 값은 최종 variance 비에서 1을 뺀 값이다. 범위·SD·항별 값은 표본 추정의 confidence interval이 아니다.

기존 `261030_figure2_conditions/model.py`의 affine 함수·모멘트와 `cases.csv`의 설정 3개를 모두 재사용한다. 패널 b의 범위는 같은 함수의 독립 균등 입력에서 해석적으로 계산하며 표본 추출이나 새 parameter 적합을 수행하지 않는다. 입력표와 코드의 hash, 범위 좌표 및 표시값은 `results/final/261112_figure2_three_panels/`에 보존한다.

SF6b의 mean 손실 예는 독립 표준정규 $Z_1,Z_2$에서 $F_0=Z_1$, $F_1=-0.8+0.125Z_1+\sqrt{1-0.875^2}Z_2$로 정의한다. 이 예는 Figure 2의 uniform distribution 예와 별개의 response 척도이며, mean 변화 −0.8과 variance 비 0.25를 동시에 갖는다. 이 구성과 SM1의 일반 경계는 mean 조건과 variance 조건을 각각 평가해야 하는 이유를 설명한다.

## 공통 비교와 반응

기존 본초 또는 처방 A의 투입량을 유지하고 B를 추가한 처방을 A 단독과 비교하였다. A량 고정은 A 유래 성분량·체내 노출·조건 민감도의 불변을 요구하지 않는다. Figure 7의 효과 후보와 조절 후보는 서로 다른 추가 후보이며, 각각 A 단독을 기준으로 평가하였다. 같은 무차원 추가량은 같은 실제 질량·효력·비용을 뜻하지 않는다.

각 비교의 공통 외생 조건 전체를 $\boldsymbol X$로 표기하고, 기존량 $\mathbf h_0$와 추가량 $b$에서

$$F_0=F(\mathbf h_0,\boldsymbol X),\qquad
F_b=F(\mathbf h_0+b\mathbf e_k,\boldsymbol X),\qquad
\Delta_b=F_b-F_0$$

로 정의하였다. $\mathbf e_k$는 추가하는 본초 좌표의 단위벡터다. 각 그림 안에서는 추가 전후에 $\boldsymbol X$의 같은 분포를 사용하지만 그림 사이의 분포·좌표·반응 척도는 같다고 두지 않았다. H–C–T–F는 본초·성분·표적·기능의 층 표기이며, 수식의 $F$는 최종 반응이다. 모든 수학 사례는 $F$가 클수록 유리하도록 정의하였다.

$$\mu_b=E[F_b],\quad V_b=\operatorname{Var}(F_b),\quad
\delta_b=\mu_b-\mu_0,\quad
V_b-V_0=\operatorname{Var}(\Delta_b)+2\operatorname{Cov}(F_0,\Delta_b).$$

일반 조건은 $\delta_b\ge0$과 $V_b<V_0$의 동시 성립이다. $\Delta_b$는 B 단독 효과가 아니라 기존 경로 변경·직접 기여·비선형 전달을 포함한 전체 변화다. SF6의 $F_1$은 $b=1$인 추가 후 반응이다. 도판의 $F_0=A$, $F_1=A+B$는 처방별 반응을 가리키는 약칭이며 두 본초 효과의 가법성을 일반 가정으로 선언하는 등식이 아니다.

## 실제 도판과 원고의 기호 대응

| 표기 | 해당 그림에서의 정의 | 다른 표기와 구별할 점 |
|---|---|---|
| A·B, H | A는 기존 처방, B는 추가 본초다. Figure 6의 H는 기존 A에 대응하는 국소 표기다. | Figure 1a의 H는 Herbs 층 전체를 뜻한다. Figure 6의 H를 새 본초나 별도 비교군으로 읽지 않는다. |
| $\mathbf h_0$; $h_b(X)$; $c_A$ | 일반식의 $\mathbf h_0$는 고정한 본초 투입량 벡터다. Figure 6의 $h_b(X)$는 H의 약리 입력 기여이고 Figure 7의 $c_A$는 제조 성분량이다. | 민감도 변경에서 $h_b(X)$가 달라져도 본초 투입량을 줄였다는 뜻이 아니다. 성분량·노출·반응 기여를 같은 양으로 읽지 않는다. |
| $\boldsymbol X$, 그림의 X | $\boldsymbol X$는 해당 비교의 외생 조건 전체다. Figure 6·7의 스칼라 X는 그 벡터의 한 좌표다. | 같은 문자 X가 그림 사이에서 같은 실제 변수를 뜻하지 않는다. 아래 분포표를 따른다. |
| $F_0,F_b,F_1$; f; $F_A,F_{\rm added}$ | Figure 6의 $f_b$는 공통 표기의 $F_b$이고, Figure 7의 $F_A,F_{\rm added}$는 각 후보 비교의 $F_0,F_b$다. | 반응 방향은 같지만 수치 척도·함수는 다르므로 그림 사이의 평균·variance 크기를 직접 비교하지 않는다. |
| $\Delta_b$; $\Delta$; $\Delta F$ | 전체 추가 변화다. SF6에서는 b=1이라 Δ, Figure 7 기존 코드에서는 ΔF로 표기한다. | Figure 6 민감도 변경과 Figure 7 조절 후보에서는 기존 A의 변화도 들어간다. |
| $g$ | SF6의 g는 $\boldsymbol\xi$에 대한 최종 반응의 민감도 벡터이며 원고에서는 $\mathbf g$로 쓴다. Figure 6의 g는 스칼라 보완 강도다. | 교수 초안의 평균 반응 함수 $g(\mathbf h)$와도 구별한다. 기호가 같아도 서로 대입할 양이 아니다. |
| $q$ | Figure 6은 $q\eta$, $\eta\sim\mathrm{Unif}[-1,1]$의 진폭이므로 해당 입력 잡음의 SD는 $q/\sqrt3$다. Figure 7은 $qZ$, $Z\sim\mathrm{Unif}[-\sqrt3,\sqrt3]$의 제조 SD다. | Figure 6·7의 q 수치를 그대로 비교하지 않는다. 후보량 b=1인 실제 도판 설정에서의 설명이다. |
| $\rho$ | Figure 1은 U·V 기여의 상관계수다. Figure 7은 공유 흡수 변수 Y의 적재량이다. | Figure 7의 조절 전 두 흡수율 상관은 s>0에서 $\rho^2$이고, 조절 후에도 그대로라고 두지 않는다. |
| $\alpha,\beta_{\max},\beta(d)$ | Figure 7의 α는 흡수 수준·민감도를 바꾸는 조절, β_max는 명시적 공유 Y 감쇠의 최대 강도이며 $\beta(d)=\beta_{\max}p(d)$다. | β_max=0에서도 α 조절은 남는다. α는 평균만 바꾸는 모수가 아니며 이론의 보완비 κ와 구별한다. |
| $\eta$, $\eta_b$ | Figure 6의 η는 독립 외생 잡음이다. 이론의 $\eta_b$는 전체 Δ에서 기존 반응과의 선형 투영을 제거한 출력 잔여다. | 이론의 잔여는 기존 반응과 무상관이지만 독립일 필요는 없고 비선형 관계도 포함한다. |
| $\kappa_b,r_b$; κ,r | SF6의 보완·잔여비는 $\kappa_b=-\operatorname{Cov}(F_0,\Delta_b)/V_0$, $r_b=\operatorname{Var}(\Delta_b)/V_0-\kappa_b^2$다. | 입력 잡음 계수 q나 Figure 7 흡수 조절 β와 같은 모수가 아니다. 출력쌍에서 얻는 요약이다. |
| U,V; $U_A,U_B$; $\mathcal U$ | Figure 1의 U,V는 A·B의 가상 반응 기여다. Figure 7의 $U_A,U_B$는 독립 흡수 조건이다. 효용은 원고에서 $\mathcal U=\mu-\lambda V$로 쓴다. | 효용식의 V는 최종 반응 variance다. Figure 1의 B 기여 V와 구별한다. 기존 Figure 7 코드·보고서의 `U`는 원고의 $\mathcal U$에 대응한다. |
| K, z, G | Figure 6은 $f=z/(1+z)$, Figure 7은 $F=G/(K+G)$이며 주 도판 K=3이다. | z는 축약 합산 입력, G는 표적 상호작용과 기능 변동을 포함한 포화 직전 입력이다. K가 같은 생물학적 반수 농도를 뜻하지 않는다. |

균등분포 기호는 원고에서 $\mathrm{Unif}$로 표기해 Figure 1의 기여 U와 구별하였다. 소스 코드의 내부 변수명은 유지하였다.

## 그림별 조건·함수와 비교 기준

| 도판 | 외생 조건과 반응 | 고정·변경한 관계와 판단 대상 |
|---|---|---|
| Figure 1 | 각 고정 설정에서 $\boldsymbol X=(Z_1,Z_2)$, 독립 표준정규. 가상 기여 U,V와 가법 최종 반응. | A량과 U의 관계를 유지한다. 낮은·높은 설정은 별도 고정 조건이며 무작위로 섞지 않는다. 정규 반응은 임의 단위로 음수도 허용하며 0은 무효과·무투여 기준이 아니다. |
| SF6 | 비포화 구성의 독립 X,Z는 $\mathrm{Unif}[-\sqrt3,\sqrt3]$. $\boldsymbol\xi=(.1X,.05Z)$, $\Sigma=\operatorname{diag}(.01,.0025)$에서 affine 출력. | A량과 Σ를 유지하고 추가 후 민감도를 달리한다. 추가 전 평균 .40·variance .01, 추가 후 평균 .60·variance 비 .50 또는 1.25다. b의 전체 경계는 이 affine 구성에만 한정되지 않는다. |
| Figure 6 | $\boldsymbol X=(X,\eta)$는 독립 $\mathrm{Unif}[-1,1]$. X는 추출 또는 생리 조건이고 $f=z/(1+z)$. | 두 관계 모두 기존 H량을 유지한다. 추출은 H의 조건별 기여도 유지하지만 민감도 변경은 그 기여를 바꾼다. 입력과 최종 반응의 variance를 따로 평가한다. |
| Figure 7 | $\boldsymbol X=(X,Z,Y,U_A,U_B,W_1,W_2,W_F)$는 독립 $\mathrm{Unif}[-\sqrt3,\sqrt3]$. 제조·흡수·표적·기능을 거쳐 $F=G/(K+G)$. | A 제조식·투입량을 유지한다. 새 후보 제조 변동 Z는 독립이며 조절 후보가 A의 흡수 관계를 바꾼다. batch와 개체 조건의 결합분포에 걸친 평균·variance·효용 선택이다. |

Figure 1b의 A는 세 사례에서 같은 기준이며 낮은 설정의 $(\mu,SD)=(0,1)$이다. 세 A+B는 $(.7,.5),(-.8,.5),(.7,\sqrt3)$이다. Figure 1c에서는 사례 1·3을 $U=t+Z_1$, $V=t+.7+\rho Z_1+\sqrt{1-\rho^2}Z_2$로 표현한다. $t=0,2.2$이며 $\rho=-.875,+.5$다. $F_0=U$, $F_1=U+V$이므로 낮은 설정의 최종 평균 .7, 높은 설정의 평균 5.1이고 variance는 각각 .25 또는 3이다. 높은 설정은 A 증량이 아니다. 사례 2는 c에서 분해하지 않는다.

SF6b의 회색 x는 Figure 1b 사례 2의 평균·variance에 맞춘 가법 구성에서 $\operatorname{Var}(\Delta)=1$, $\operatorname{Cov}(F_0,\Delta)=-.875$를 두어 얻은 점이다. 이 명시한 대응에서만 $\kappa=.875,r=.234375,\delta=-.8$이다. Figure 1b의 두 주변분포만으로 κ,r를 유일하게 구한 것이 아니다. 다른 파란·주홍 점은 SF6의 별도 유계 구성이다. 두 그림의 숫자를 하나의 처방 계수로 연결하지 않는다.

## 평균 유지·variance 비·선택의 범위

Figure 6의 선은 η=0을 대입한 조건부 반응이고 평균은 전체 $(X,\eta)$ 적분으로 구했다. Figure 7b는 네 α의 전체 외생 조건을 적분한 평균과 최종 variance 비를 표시한다. c는 같은 α·q에서 β_max=.8−0의 평균 차이에 1,000을 곱한 값이다. d·e는 각각 $\operatorname{Var}(F_{\rm added})/\operatorname{Var}(F_A)$와 $\operatorname{Var}(G_{\rm added})/\operatorname{Var}(G_A)$다. 분모는 같은 반응·K·조건의 A이며 F와 G의 variance를 교차해서 나누지 않는다. α는 모양, β_max는 파선/실선으로 표시한다. b에서만 빈/채운 표식이 q=.05/.28을 구별한다. A의 모멘트는 q·α·β에 무관하므로 공통 기준점 하나로 표시했다.

SF6의 일반 조건은 정확한 부등식이다. Figure 7의 계산 판정에는 평균 차이 −10⁻⁷까지 수치 오차로 허용했고, 별도의 1% 손실 허용 평가는 엄격한 평균 유지와 구별했다. Figure 7의 선택은 이진 성공 판정 대신 실제 계산한 $\mu,V$로 $\mathcal U$를 비교한다. λ는 그 F 척도에서 variance를 평가하는 가중치이고 그림 사이에 같은 숫자를 공유하는 임상 기준이 아니다. 표시 창·사후 설정·동률 처리는 Methods_Multilayer_Candidate_Comparison을 따른다.

출력의 음의 covariance만으로 포화를 배제하지 않았다. SF6의 affine 예는 포화를 사용하지 않으며, Figure 6은 두 입력 variance도 감소하지만 최종 감소의 인과 기여율을 분해하지 않는다. Figure 7은 α=.25·β=.8의 입력·출력 공동 감소와 α=.5·작은 q의 출력만 감소를 구별한다. β_max=0은 공유 Y의 명시적 감쇠만 제거하며 α의 흡수 수준·민감도 변경은 남긴다. 같은 α·q의 β 차분과 A 대비 추가 전후 차이는 서로 다른 비교다. 전체 ρ·K 대조는 보충자료에 유지하였다.

## 세 가지 기하학과 표식

| 표현 | 좌표·고정 조건과 읽는 범위 |
|---|---|
| Figure 1c | 기여 (U,V)의 공동 정규분포. 타원은 Mahalanobis 거리 1, 약 39.3%의 확률 영역이다. 타원 위 빈 원의 좌표합은 같은 설정 F의 평균±SD 위치와 대응하지만 두 영역의 포함 확률은 같지 않다. 평균점 연결은 설정 간 차이이고 타원 기울기는 설정 내 관계다. |
| SF6c,d | 고정 외생 좌표 ξ의 covariance contour와 출력 민감도. ξ는 처방량 h의 좌표가 아니며 타원은 균등분포의 지지집합이나 확률 영역이 아니다. 화살표는 공통 배율의 민감도 벡터이고 d는 평균을 제거한 ±1 SD다. 이 affine 구성에서는 투영이 정확하다. |
| Figure 7 보충 | 처방에 따라 바뀌는 실제 모형 노출 $(e_A,d)$의 covariance와 조건부 평균 $m(e)$의 민감도. 기존 α=.5·β=.8 조건을 사용한다. 투영은 노출에서 전달된 variance의 국소 근사이며 후단 변동을 더한 전체 variance나 Figure 7b의 평균–variance 처방 공간과 구별한다. |

이 도형과 Figure 6의 η 지지범위 띠는 모두 생물학적 표본·신뢰구간이 아니다. 정규분포의 가상 타원, 균등 입력의 covariance contour, 비선형 노출의 근사 투영을 같은 분포나 같은 확률 영역으로 합치지 않았다.

## 원고 역할과 근거의 연결

Figure 1은 서론에서 왜 평균과 variance를 함께 평가하는지 소개한다. SF6와 Theory_MeanVariance는 일반 조건과 적용 범위를 제시한다. Figure 6은 생물학적으로 해석 가능한 두 관계를 가정해 조건을 구체화하고, Figure 7은 다층 전달·새 변동·포화가 성립과 선택을 바꾸는지 다룬다. 따라서 네 그림을 같은 가상 처방의 연속적인 실측 검증이나 독립 증거 네 건으로 세지 않았다.

교수 초안 §7은 초기 처방 A+B에 후보 C 또는 D를 추가한다. 현행 도판은 그 기존 처방의 역할을 A로 묶어 표기한 축약 비교이며 초안의 개별 본초 A와 같은 물질을 뜻하지 않는다. 직접 효과 후보와 조절 후보라는 비교 의도를 계승하되 함수·계수·평균 보존 조건을 그대로 이식한 것으로 쓰지 않았다.

| 출처 | 인용하는 위치·의미 | 해당하지 않는 주장 |
|---|---|---|
| 교수 초안 §3–4·Theorem 4.1·§7, ISAMS 발표 19쪽 | 기존량 유지 추가, 평균–variance 효용, 직접 효과·조절 후보 및 공동 기여 도식의 출발점. 일반 조건의 채택식은 Theory_MeanVariance §2–4를 따른다. | Figure 7의 실제 함수·α·q를 교수 초안의 실측값으로 인용하지 않는다. |
| Li2019 Table 5; Han2021 세포 시험·Figure 5 | Figure 6 추출 시나리오의 반대 수율 변화와 별도 공통 약리 반응 근거. 생물학적 관측과 가정의 경계를 따른다. | 수율→동일 효과 단위 환산·병용 가법식·기울기·포화 계수는 가정이다. |
| Liu2022 §2.6·Table 2 | Figure 6 민감도 변경 및 Figure 7 조절 후보의 배경: 같은 황백량에 창출을 더해 기존 성분 노출이 달라질 수 있음. | 해당 생리 X의 기울기 감소, 평균 흡수 조절식 또는 최종 기능 variance 감소를 직접 측정한 근거가 아니다. |

Figure 1의 표현 참고 논문은 기존 설계 기록의 제작 근거로 보존하였다. 본초의 기능 반응 실증 인용과 구별한다. 인용 번호는 전체 원고 편집에서 통합하며 이번에는 저자·연도와 원문 절·표의 대응을 유지하였다.
