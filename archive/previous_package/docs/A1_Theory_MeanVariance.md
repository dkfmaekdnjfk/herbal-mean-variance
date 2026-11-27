---
title: "본초 추가의 평균–variance 조건 — 일반 조건·존재 구성과 층별 전달 — 261102 수정안"
tags: [paper, theory, H-C-T-F, variance, manuscript-draft]
status: draft
date-created: 2026-10-30
date-modified: 2026-11-02
---

> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 본초 추가의 평균–variance 조건

이 문서는 본초 추가의 일반 조건·비포화 존재 구성·층별 전달을 기술하는 상세 Theory 수정안이다. 기본 이론 초안의 고정 기여 관계를 전체 추가 전후 변화로 확장하여 해석하고, Figure 2·6·7의 비교 조건을 연결한다. 기존량 유지의 병용과 조절 경로에는 Bisaso 등, 2026의 선례가 있으며, 일반 variance 항등식은 관계별 성립·실패를 평가하는 기준으로 사용한다. 공통 외생 벡터와 그림별 국소 변수의 대응은 공통 표기와 그림별 정의에 기술한다.

## 1. 비교 대상과 출력

기존 처방량을 $\mathbf h_0$, 새 본초의 추가량을 $b\ge0$라고 하자. 공통 외생 조건 전체를 $\boldsymbol X$로 표기하면

$$F_0=F(\mathbf h_0,\boldsymbol X),\qquad F_b=F(\mathbf h_0+b\mathbf e_k,\boldsymbol X),\qquad \Delta_b=F_b-F_0.$$

$\mathbf h_0$의 기존 본초량은 고정한다. $\boldsymbol X$에는 원료·제조 조건, 체내 동태, 개체 생리와 후단 잡음을 포함하며, 새 본초에만 작용하는 변동도 넣을 수 있다. 그 경우 추가 전에는 해당 성분의 계수가 0이다. 처방에 따라 **외생 조건에서 노출·반응으로 가는 함수는 달라질 수 있다.** 따라서 외생 조건의 분포를 공통으로 두어도 성분 노출의 covariance가 같을 필요는 없다.

$F$는 클수록 좋은 효과가 되도록 정한 최종 반응이다. 혈당처럼 낮을수록 좋은 원지표를 쓰면 방향을 먼저 변환하고 평균 유지 조건을 해석한다. 반응의 척도와 관측 단위를 고정하며, $F_0,F_b$의 2차 모멘트가 유한하다고 가정한다. 반복 측정 오차만의 감소와 최종 반응 전체의 variance 감소는 구별한다.

평균 목표를 만족하면서 산포를 줄이는 설계는 강건 설계의 방법론적 선례에 놓인다. Vining과 Myers의 dual-response 접근은 통제 가능한 설정에 따른 평균과 산포의 반응표면을 따로 적합하고, 한 반응에 제약을 두어 다른 반응을 최적화한다[28]. 이 관점에서 본 원고의 본초량·추가량은 통제 설정에, 처방을 고정한 상태에서 외생 조건에 걸친 최종 반응의 변동은 설정 내 산포에 대응한다. 기존 A량을 고정하고 B의 추가량이나 후보를 비교하는 설계는 일반 강건 설계의 허용 설정을 제한한 문제로 표현할 수 있다.

본 원고는 이 공동 평가의 관점에서, 추가가 기존 반응 관계와 새 변동을 바꿀 때 평균 유지와 최종 variance 감소가 함께 성립하는 조건을 구체화한다. 이 방법론적 대응은 식(1)–(4)의 정확한 관계에 이차 반응표면 적합이나 정규분포 가정을 추가하지 않는다. Figure 6·7의 관계별 비교는 구조를 명시한 가상 모형의 결과이며, Vining과 Myers의 반응표면을 본초 자료에 재적합한 결과와 구별한다.

## 2. 일반 추가 전후 조건

$\mu_0=E[F_0]$, $V_0=\operatorname{Var}(F_0)$, $\delta_b=E[\Delta_b]$라 두면

$$E[F_b]-E[F_0]=\delta_b,$$
$$\boxed{\operatorname{Var}(F_b)-V_0
=\operatorname{Var}(\Delta_b)+2\operatorname{Cov}(F_0,\Delta_b).}\tag{1}$$

따라서 **평균 효과를 유지하면서 variance가 엄격히 줄어드는 필요충분조건**은

$$\boxed{\delta_b\ge0,\qquad
2\operatorname{Cov}(F_0,\Delta_b)<-\operatorname{Var}(\Delta_b).}\tag{2}$$

증명은 $F_b=F_0+\Delta_b$의 평균과 variance를 전개하면 끝난다. 이 결과에는 가법 생물학, 정규분포, 선형 전달, 기존 민감도 고정이 필요하지 않다. 다만 $\Delta_b$는 **후보 본초의 단독 효과**가 아니라, 직접 기여·기존 경로의 변화·상호작용·포화를 모두 포함한 추가 전후의 전체 변화다. $V_0=0$이거나 $\operatorname{Var}(\Delta_b)=0$이면 엄격한 감소는 불가능하다.

이 식은 성공 여부를 정확히 판정하지만 감소의 생물학적 원인을 식 하나로 식별하지는 않는다. 특히 포화도 $\operatorname{Cov}(F_0,\Delta_b)<0$을 만들 수 있다. 따라서 **출력에서의 음의 covariance를 성분 사이 상쇄의 증거로 곧바로 읽지 않는다.** 포화 전 입력, 기전 제거 대조와 전체 출력의 비교가 따로 필요하다.

서로 다른 동물군의 평균·SD만으로는 $\operatorname{Var}(\Delta_b)$와 $\operatorname{Cov}(F_0,\Delta_b)$를 각각 알 수 없다. 두 항은 공통 조건을 어떻게 대응시키는지에 의존한다. 합인 추가 전후 variance 차이는 주변분포로 정해지지만, 항별 원인 설명에는 명시한 구조 모형이나 대응 자료가 필요하다. 시뮬레이션의 공통 난수는 이 모형 안의 대응을 구현하며 실측 대응 관측을 대신하지 않는다.

### 2.1 보완과 새 잔여 변동의 경계

$V_0>0$일 때 다음과 같이 **계산된 출력 관계를 재표현**한다.

$$\kappa_b=-\frac{\operatorname{Cov}(F_0,\Delta_b)}{V_0},\qquad
\eta_b=\Delta_b-\delta_b+\kappa_b(F_0-\mu_0).$$

그러면 $E[\eta_b]=0$, $\operatorname{Cov}(F_0,\eta_b)=0$이며

$$F_b=\mu_0+\delta_b+(1-\kappa_b)(F_0-\mu_0)+\eta_b,$$
$$\tau_b^2=\operatorname{Var}(\eta_b)
=\operatorname{Var}(\Delta_b)-\frac{\operatorname{Cov}(F_0,\Delta_b)^2}{V_0}\ge0,$$
$$\boxed{\frac{\operatorname{Var}(F_b)}{V_0}
=(1-\kappa_b)^2+\frac{\tau_b^2}{V_0}.}\tag{3}$$

따라서 성공 조건은 다음 형태로도 쓸 수 있다.

$$\boxed{\delta_b\ge0,\qquad
\frac{\tau_b^2}{V_0}<\kappa_b(2-\kappa_b).}\tag{4}$$

variance 감소에는 $0<\kappa_b<2$가 필요하다. $\kappa_b$가 양수여도 잔여 변동이 허용량을 넘으면 실패하며, 과도한 보완으로 $\kappa_b\ge2$가 되어도 실패한다. $\eta_b$는 $F_0$와 무상관이지만 독립일 필요는 없다. 비선형 관계도 잔여 변동에 포함한다.

$\kappa_b$와 $\tau_b$는 고정한 비교의 출력에서 얻는 요약이며, 이 재표현을 위해 생물학적 관계를 선형으로 가정할 필요는 없다. 두 값을 자유롭게 선택할 수 있는 설계 변수로 보지는 않는다. 그림에서는 잔여 변동의 variance 비를 $r_b=\tau_b^2/V_0$로 표기한다.

### 2.2 성공 영역이 비어 있지 않음을 보이는 구성 예

식(2)의 판정에 더해 어떤 관계에서 추가량의 성공 구간이 존재하는지 보인다. 다음과 같은 반응 관계를 가정한다.

$$F_b=\mu_0+\delta b+(1-\kappa b)(F_0-\mu_0)+b\eta,$$
$$E[\eta]=0,\quad\operatorname{Cov}(F_0,\eta)=0,\quad
\operatorname{Var}(\eta)=\tau^2.$$

이 모형에서는

$$E[F_b]-\mu_0=\delta b,$$
$$\operatorname{Var}(F_b)-V_0=-2\kappa bV_0+b^2(\kappa^2V_0+\tau^2).$$

$V_0>0$, $\delta\ge0$, $\kappa>0$이면

$$\boxed{0<b<\frac{2\kappa V_0}{\kappa^2V_0+\tau^2}}\tag{5}$$

에서 평균 유지와 variance 감소가 함께 성립한다. 이는 명시한 모형의 존재 결과이며 임의의 본초에서 저용량 효과를 보장하지 않는다. 반응의 물리적 범위와 허용 용량은 별도로 확인한다.

구체적으로 $X,Z$를 독립인 $[-\sqrt3,\sqrt3]$의 균등분포로 두어 각각의 variance를 1로 정한다.

$$F_0=0.4+0.1X,$$
$$F_b=F_0+b(0.20-0.05X+0.05Z).\tag{6}$$

기존 A량은 유지하고 새 본초의 기여는 모든 상태에서 양수로 둔다. 단위 추가량당 기여의 최솟값은 $0.20-0.10\sqrt3\approx0.0268$이며 새 변동 $Z$도 들어온다. $0\le b\le2$에서는 반응이 $[0,1]$에 머물고 절단·비선형 포화를 쓰지 않는다. $\kappa=.5$, $\delta=.20$, $V_0=.01$, $\tau^2=.0025$이므로 성공 구간은 $0<b<2$이다. $b=1$이면

$$E[F]:0.4\to0.6,\qquad\operatorname{Var}(F):0.01\to0.005.$$

A에 남는 $X$ 민감도와 B의 새 변동은 모두 0이 아니다. 이 가상 예는 직접 효과와 새 변동을 추가해도 반대 방향 기여가 충분하면 variance가 줄 수 있음을 보인다. 특정 본초의 실측값은 아니다.

## 3. 기본 선형 근사식을 유지할 수 있는 범위와 기존 관계의 변경

기본 선형 근사식은 기존 블록을 고정한 국소 가법 근사에서 유지할 수 있다. 기존 변동 좌표를 $O$, 새 좌표를 $k$라 두고 각 처방에서 올바르게 정의한 민감도 $g$와 covariance $\Sigma$를 쓰면

$$V_0^{\rm lin}=(g_O^0)^\top\Sigma_{OO}^0g_O^0,$$
$$V_1^{\rm lin}=(g_O^1)^\top\Sigma_{OO}^1g_O^1
+2g_k^1(g_O^1)^\top c_{Ok}^1+(g_k^1)^2\sigma_{k,1}^2.$$

따라서

$$\boxed{\Delta V^{\rm lin}=R_{\rm old}
+2g_k^1(g_O^1)^\top c_{Ok}^1+(g_k^1)^2\sigma_{k,1}^2,}\tag{7}$$
$$R_{\rm old}=(g_O^1)^\top\Sigma_{OO}^1g_O^1
-(g_O^0)^\top\Sigma_{OO}^0g_O^0.$$

$R_{\rm old}=0$이면 음의 교차항이 새 variance 항을 넘어야 한다는 기본 선형 근사식으로 돌아간다. 기존 민감도와 기존 covariance 블록을 각각 고정하면 $R_{\rm old}=0$이 된다. 일반 비선형 모형에서 보장되지는 않지만 가법·선형의 특수한 모형에서는 두 고정 조건이 함께 성립할 수 있다. 감사 주석의 “동시에 성립할 수 없다”는 일반적 단정은 수정한다.

B가 A의 민감도나 흡수를 바꾸면 $R_{\rm old}$를 포함해야 한다. 예를 들어 단위 variance의 독립인 $X,Z$에서 $F_0=X$, $F_1=.4X+.1Z$이면 기존 블록 변화는 $-.84$, 새 항은 $.01$, 교차항은 0이므로 전체 변화는 $-.83$이다. 새 후보와의 음의 교차항이 없어도 기존 경로 변경으로 감소한다. 이는 식(2)와 모순되지 않는다. 전체 변화 $\Delta=-.6X+.1Z$는 기존 반응과 음의 covariance를 갖는다.

식(7)은 선형 근사 출력의 variance에는 정확하지만 실제 비선형 출력에는 근사다. $F_s=L_s+R_s$라고 쓰면

$$|\operatorname{Var}(F_s)-\operatorname{Var}(L_s)|
\le 2\sqrt{\operatorname{Var}(L_s)\operatorname{Var}(R_s)}+\operatorname{Var}(R_s)=e_s.$$

따라서 $\Delta V^{\rm lin}<-(e_0+e_1)$까지 확인하면 감소 부호를 보장할 수 있다. 잔여 오차를 평가하지 않았다면 국소식만으로 전체 모형의 부호를 보장하지 않고 Figure 6·7처럼 원래 함수를 직접 계산한다. $h$ 공간을 쓸 때에는 변동이 실제로 $h$의 교란으로 표현된다는 조건이 필요하다. 이 조건은 Appendix A의 단순 전치곱으로 자동 확보되지 않는다.

## 4. Appendix A 대체안: 층별 잡음의 전방 전달

### 4.1 변수와 미분의 구별

교수님 원고의 cascade를 유지한다.

$$c=\sigma_c(W_{hc}^\top h+\epsilon_c),\qquad
 t=\sigma_t(W_{ct}^\top c+\epsilon_t),\qquad
 F=\sigma_f(w_{tf}^\top t+\epsilon_f).$$

$h\in\mathbb R^{N_h}$는 처방량, $c\in\mathbb R^{N_c}$는 성분, $t\in\mathbb R^{N_t}$는 표적이다. $W_{hc}$의 크기는 $N_h\times N_c$, $W_{ct}$는 $N_c\times N_t$, $w_{tf}$는 $N_t\times1$이다. $\epsilon=(\epsilon_c,\epsilon_t,\epsilon_f)\in\mathbb R^m$, $m=N_c+N_t+1$이며 결합 covariance를 $\Sigma_\epsilon$이라 한다. 층간 상관을 허용하고 잡음의 평균은 0으로 정한다.

무잡음 작동점에서 $D_c=\operatorname{diag}(\sigma_c')$, $D_t=\operatorname{diag}(\sigma_t')$, $d_f=\sigma_f'$라 두면 층별 주입 좌표에 대한 출력의 전체 미분은

$$q_c=d_fD_cW_{ct}D_tw_{tf},\qquad q_t=d_fD_tw_{tf},\qquad q_f=d_f,$$
$$q=\nabla_\epsilon F=(q_c^\top,q_t^\top,q_f)^\top.$$

처방량에 대한 미분은 별도로

$$\boxed{\nabla_hF=W_{hc}q_c}\tag{8}$$

이며 $\nabla_\epsilon F$와 구별한다. 작은 잡음을 보는 1차 근사에서

$$\boxed{\operatorname{Var}(F)\approx q^\top\Sigma_\epsilon q.}\tag{9}$$

이 식은 affine cascade에는 정확하며 선형 출력의 2차 모멘트에는 정규분포가 필요 없다. 일반 비선형 cascade에는 작은 변동에 대한 delta 근사이고 모형 전체의 정확한 variance는 적분·시뮬레이션으로 평가한다. 원료량 자체의 교란도 있으면 $\epsilon_h$를 외생 벡터에 추가하고 그 민감도와 다른 층과의 결합 covariance를 명시한다.

평균도 같은 좌표에서 $E[F]\approx F(h,0)+\tfrac12\operatorname{tr}(H_\epsilon F\,\Sigma_\epsilon)$로 근사하거나 원래 함수의 기댓값을 계산한다. 입력 등가 잡음이 실제로 존재하는지 보이지 않은 상태에서 $H_hF$와 층별 잡음을 섞지 않는다.

### 4.2 중간 상태를 함께 쓸 경우

잡음이 없는 중간 preactivation의 처방량 Jacobian은 각 블록을 세로로 연결한다.

$$J_h=\begin{bmatrix}
W_{hc}^\top\\
W_{ct}^\top D_cW_{hc}^\top\\
w_{tf}^\top D_tW_{ct}^\top D_cW_{hc}^\top
\end{bmatrix}\in\mathbb R^{m\times N_h}.$$

그러나 이 $J_h$에 앞의 전체 잡음 미분 $q$를 다시 곱하면 각 층을 지나는 같은 경로를 중복 계산한다. 현재 세 층의 구조에서는 $J_h^\top q=3\nabla_hF$이다. 전체 미분과 직접 미분, 종속 중간 상태와 각각의 주입 좌표를 구별해야 한다.

주입 잡음에서 각 preactivation의 변화로 가는 전방 행렬은

$$L=\begin{bmatrix}
I&0&0\\
W_{ct}^\top D_c&I&0\\
w_{tf}^\top D_tW_{ct}^\top D_c&w_{tf}^\top D_t&1
\end{bmatrix}.$$

그러면 $\Sigma_a=L\Sigma_\epsilon L^\top$이고

$$d_f^2(\Sigma_a)_{ff}=q^\top\Sigma_\epsilon q.$$

종속 중간 상태의 covariance를 전방으로 전달한 식과 주입 잡음에 대한 출력 미분식이 같은 값을 준다.

### 4.3 감사 결론의 유효 범위도 교정

$J_h^\top\Sigma_\epsilon J_h$는 대수적으로 유효한 양의 준정부호 행렬이며 $J_h^\top\epsilon$의 covariance다. 다만 이를 물리적인 입력 등가 잡음이라고 부르거나, 이 행렬과 $\nabla_hF$만으로 모든 후단 variance를 보존한다고 결론 내릴 수는 없다. $J_h$의 전치는 일반적인 역연산이 아니다. $\nabla_hF=0$이어도 후단 잡음으로 variance가 양수일 수 있다.

단일 출력의 variance만 맞추는 $h$ 공간 행렬은 $\nabla_hF\ne0$이면 구성할 수 있지만 유일하지 않고 전체 중간 상태·층별 잡음을 보존하지도 않는다. 따라서 어떤 $h$ 공간 표현도 불가능하다고 확대하지 않는다.

260910 감사 코드의 수치 반례는 전치곱 환원의 실패를 보이지만 [4]의 보편적 등가 조건 서술은 그대로 사용하지 않는다. 고정한 $q,g,J_h$에 대해 모든 양의 준정부호 $\Sigma$에서

$$q^\top\Sigma q=g^\top J_h^\top\Sigma J_hg$$

가 성립할 필요충분조건은 $qq^\top=(J_hg)(J_hg)^\top$, 즉 $q=\pm J_hg$이다. $J_h^\top J_h=I$만으로는 충분하지 않다. 예를 들어 $J_h=(1,0)^\top$, $q=(1,1)^\top$, $g=J_h^\top q=1$, $\Sigma=I$이면 $J_h^\top J_h=1$이지만 원래 variance는 2, 축약값은 1이다. 과거 코드·로그는 사료로 보존하고 이 교정안을 연결한다.

## 5. Figure 1·6·7과의 연결

| 그림·조건 | 일반식에 넣는 내용 | 무엇을 판단하는가 |
|---|---|---|
| Figure 1b·c 사례 1의 낮은 설정 | $\delta=.7$, $V_0=1$, $\operatorname{Var}(\Delta)=1$, $\operatorname{Cov}(F_0,\Delta)=-.875$ | $V_1=.25$이다. 평균 하락 사례 $\delta=-.8$은 같은 variance 감소에도 평균 유지에는 실패한다. 양의 covariance 사례 $.5$는 $V_1=3$이다. |
| Figure 6, 추출의 반대 기여 | 입력 $z_0=1+.45X$, $z_1=1.6+(.45-.3g)X+q\eta$, 독립인 $X,\eta\sim\mathrm{Unif}[-1,1]$ | 입력 감소 조건은 $q^2<.27g-.09g^2$이다. $g=.8,q=.12$에서 입력 variance 비는 $.288889$이며 비선형 출력은 원래 함수로 별도 계산한다. |
| Figure 6, 기존 민감도 조절 | 기존 기여 $1+.5X/(1+1.4b)$, 새 기여 $b(.12+.08\eta)$ | A량을 유지해도 A의 $X$ 민감도가 달라진다. 식(7)의 $R_{\rm old}$를 반드시 포함한다. |
| Figure 7, 조절 후보 $s=.19,K=3,q=.05$ | 출력의 $\delta=.041990$, $\kappa=.070595$, $r=.091626$, 허용 경계 $.136207$ | 평균 증가·출력 variance 비 $.955420$. 입력 비 $1.160145$는 증가하므로 출력 감소를 포화와 분리된 상쇄의 증거로 읽지 않는다. |
| Figure 7, 같은 후보 $q=.28$ | 출력의 $\delta=.038231$, $\kappa=.064684$, $r=.151933$, 허용 경계 $.125183$ | covariance가 음수여도 잔여비가 경계를 넘어 출력 variance 비 $1.026749$로 실패한다. 입력 비 $1.223292$도 증가한다. |

Figure 1c의 낮은·높은 설정은 서로 다른 고정 조건이므로 합쳐서 covariance를 계산하지 않는다. Figure 2의 회색 x는 Figure 1b 사례 2의 모멘트에 맞춘 가법 대응을 명시한 구성이지 두 주변분포만으로 얻은 고유한 κ·r가 아니다. Figure 6의 $q$는 $\mathrm{Unif}[-1,1]$에 곱하는 진폭인 반면 Figure 7의 $q$는 표준화한 후보 잡음의 SD이다. 숫자를 직접 동일시하지 않는다. 위 Figure 7 값은 기존 seed 261029의 저장표에서 가져왔으며 독립된 새 자료나 새 모형 적합이 아니다.

위 표의 Figure 7 두 행은 기존 α=.5·β_max=.8 설정의 저장값을 보존한 대입 예다. 현행 Figure 7a–f는 여기에 α와 β_max 제거 대조를 더해, 입력·출력 공동 감소와 출력만 감소하는 경우를 구별한다(현행 Figure 7 결과; 전체 조건과 기존 기하학). α와 β_max는 해당 모형의 관계를 정하는 값이며 §2.1의 출력 요약 κ_b·잔여비 r_b와 동일한 모수가 아니다.

Figure 2는 정확한 일반 조건·성립 가능한 구성·국소 기하학의 적용 범위를 설명한다. Figure 6은 조건을 만드는 서로 다른 생물학적 관계를, Figure 7은 층을 거치며 성립·실패하는 과정과 선택을 계산한다. 실측 Figure 8은 평균·표본 variance에 따른 선택과 불확실성을 다루며 이론의 분해항을 실측으로 확인한 것은 아니다.

## 6. 평균–variance 선택과 기하학의 범위

$$\mathcal U_b-\mathcal U_0=\delta_b-\lambda[\operatorname{Var}(F_b)-V_0].$$

Vining과 Myers는 평균 목표 또는 산포를 제약하면서 다른 반응을 최적화하고, 서로 다른 제약에서 얻는 절충안을 비교하였다[28]. 본 원고의 평균−λvariance 효용은 평균과 산포의 절충을 가중합으로 평가한다. 제약형과 가중합형은 같은 공동 평가의 목적을 다루는 방식이며, 방식의 차이 자체를 새로운 최적화 원리로 제시하지 않는다. 또한 모든 허용 처방에서 두 방식의 해가 일대일로 대응한다고 가정하지 않는다. Figure 7에서는 정한 후보 집합의 평균과 최종 variance를 계산하여, 관계 조절과 후보 자체 변동이 λ에 따른 선택을 어떻게 바꾸는지 비교한다.

식(2)가 성립하면 모든 $\lambda>0$에서 $\mathcal U_b>\mathcal U_0$이다. $\lambda=0$에서는 $\delta_b=0$이면 동률이다. variance가 증가해도 평균이 충분히 증가하면 일부 $\lambda$에서 선택될 수 있으므로 variance 감소의 실패가 후보의 항상 열등함을 뜻하지는 않는다. 이 효용은 정한 반응 척도·분포·가중치에서 평균 이득과 산포 비용을 함께 평가한다.

선택식의 적용 범위를 설명하는 가상 예로, $F_0=0.4$가 항상 일정하고 $F_b$가 공통 조건 분포에서 각각 확률 1/2로 0.4 또는 0.8이라고 하자. 모든 조건에서 $F_b\ge F_0$이고 일부 조건에서는 효과가 더 크지만, 점수는 $\mathcal U_0=0.4$, $\mathcal U_b=0.6-0.04\lambda$여서 $\lambda>5$이면 기존 처방을 선택한다. 이 식은 좋은 방향으로만 커진 반응의 차이에도 variance 비용을 부과한다. Figure 7·8의 선택은 정한 반응 척도·후보 집합·가중치에서 해석하며, 평균 유지와 variance 감소의 공동 개선은 이 두 모멘트와 모든 λ>0에서 명시한 점수의 우위를 뜻한다. 개별 조건의 반응과 임계값 미달 확률은 별도의 평가량이다.

교수님 원고 Theorem 4.2의 Rayleigh 하한은 고정한 $\Sigma$와 고정한 민감도 norm에서의 이차형식 하한으로 유지할 수 있다. 실제 처방량 공간에서 달성할 수 있는 민감도·covariance는 함께 변할 수 있으므로 그 하한을 실제 처방의 최적점과 동일시하지 않는다. 좌표 단위를 바꾸면 벡터·covariance도 함께 변환한다. Figure 7 노출 타원의 투영은 $\operatorname{Var}(E[F\mid\mathrm{exposure}])$의 국소 근사이며 전체 variance에는 $E[\operatorname{Var}(F\mid\mathrm{exposure})]$도 더한다.

같은 최종 반응의 평균과 variance를 사용하는 한, 후보가 A보다 평균이 높고 variance가 작으면 A 대비 효용 우위는 모든 λ≥0에서 유지된다. 반면 Figure 7처럼 조절 항이 후보의 variance를 낮추어도 그 값이 A보다 크면, 평균 이득 때문에 중간 λ에서 선택되다가 큰 λ에서는 A로 돌아갈 수 있다. 이 비교는 알려진 효용식에서 각 모형의 관계·새 변동이 어떤 후보 선택을 만드는지 구체화한 결과다. 낮은 CV만으로는 같은 판단을 할 수 없다. 양의 평균 μ의 CV는 SD/μ이므로 평균 변화와 함께 해석해야 하며, 반응의 기준점을 옮기면 CV도 달라진다. 본 원고는 정한 반응 척도의 절대 variance와 평균을 사용하고 임상적으로 추정한 λ를 제시하지 않는다.

## 7. 재현과 검증 근거

- 검증 모듈 README, 변수 정의
- 검증 JSON, 그림별 일반식 대입표
- 기존 Appendix A 감사 코드, 당시 출력
- PLAN 261030 Figure 2 성립 조건과 교수 초안 교정안: 원문 대조·그림 계획·교정 목록

이번 검증에서는 층별 잡음 미분과 처방량 미분을 중앙차분으로 대조했다. 전방 covariance 전달과 $q^\top\Sigma_\epsilon q$의 일치, 잘못된 전치곱의 반례와 고정 블록의 특수 예도 확인했다. Figure 6 원래 함수를 96점 구적법으로 계산하고 Figure 7 저장표를 식(1)·(3)에 대입했다. 기존 모형과 기존 그림 수치는 수정하지 않았다.

## References

28. Vining GG, Myers RH. Combining Taguchi and response surface philosophies: A dual response approach. *J Qual Technol*. 1990;22(1):38–45. [doi:10.1080/00224065.1990.11979204](https://doi.org/10.1080/00224065.1990.11979204).
