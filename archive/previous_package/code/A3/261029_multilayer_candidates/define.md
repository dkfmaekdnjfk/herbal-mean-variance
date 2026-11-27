> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수·변수와 산출물 정의

- `Config`: 기존 `d`, `q`, `s`, `rho`, `beta`, 표적·기능 계수 및 `K`를 유지한다. `d`와 `beta`는 `legacy`에만 사용한다. 새 후보의 제조식은 `0.5 + q Z`이며 제조 반대 기여는 두지 않는다.
- `a_dose`: 기존 A 투입량. 본 분석에서는 1로 고정하며 단독 후보 검산에서만 0으로 둔다.
- `candidate_dose`: 추가 후보 투입량. 본 비교에서는 1, 용량 0 환원 검산에서는 0. 무차원 설정량이며 같은 약리 효력·비용을 뜻하지 않는다.
- `beta_max`: 조절 후보 성분 노출에 따른 공유 Y 민감도 감소의 최대 비율, 기본 0.8. `pD = eadded/(reg_half+eadded)`, `betaD = beta_max*pD`.
- `reg_half`: 위 조절의 반수 노출량, 기본 0.25. 실측값이 아니다.
- `uptake_max`: 후보량에 따른 A 평균 흡수 변화의 최대 비율, 기본 0.5. 조절 후 흡수율 `rpre`의 남은 범위에 `uptake_max*pD*(1-rpre)`를 더한다. 0이면 계획의 민감도 조절만 있는 대조다. 출력 포화와는 다른 흡수 단계의 가상 관계다.
- `draws`: 기존 8개 독립 표준화 균등 변수 X,Z,Y,UA,UB,W1,W2,WF를 유지한다. X는 A 제조, Z는 후보 고유 제조, Y는 공유 흡수, UA/UB는 성분별 독립 흡수, W1/W2/WF는 표적·기능 변동이다.
- `evaluate(x,cfg,candidate)`: `A`는 기존 처방, `effect`는 A에 직접 표적 입력 후보 추가, `regulator`는 직접 표적 입력 없이 A 흡수 관계를 바꾸는 후보 추가, `legacy`는 기존 A+B 식이다.
- `eadded`: 실제 추가 후보의 유효 성분 노출. `eb`는 표적에 직접 들어가는 노출이고 조절 후보에서 0이다. 조절 후보의 자체 변동은 eadded→betaD 및 평균 흡수 변화→ea로 전달된다.
- `downstream`: 기존 두 병렬 표적과 상호작용·기능 변동을 적용해 기능 입력 `signal`과 출력 `f`를 구한다. `f=signal/(K+signal)`, 높을수록 유리한 0–1 무차원 가상 반응이다.
- 초기 탐색 기준은 `s=0.20`이며, 최종 설명용 단면은 전체 격자에서 사후 선정한 `s=0.19`다(`settings.json`의 선정 규칙). 주 비교의 `rho=1`, 두 번째 표적 가중치 0.55, 표적·기능 변동 0.12, 표적 곱 항 0.5, `K=3`; K=0.5는 포화 대조다. 기존 K=3 자체는 과거 탐색에서 선택한 값이다.
- `q`: 추가 후보 제조식의 독립 변동 표준편차. 0–0.28, 57점. 모든 q에서 성분량≥0이다. q=0은 전체 변동 0이 아니다.
- 수치 방법: SciPy Sobol scrambled QMC를 균등 U[−√3,√3]로 변환한다. 같은 난수점으로 후보를 비교하며 실제 paired 관측이 아니다. 별도 seed·곱 적분은 계산 오차를 확인한다.
- μ·V: 각 고정 처방과 조건에서 가정한 외생 분포에 걸친 평균·variance. `delta_mean = μ_candidate−μ_A`, `delta_var=V_candidate−V_A`, `ratio=V_candidate/V_A`.
- 평균 유지: 수치 오차 허용 10⁻⁷ 아래에서 Δμ≥−10⁻⁷. 별도로 1% 허용 손실도 표시한다. 가중치 선택은 이러한 이진 판정 대신 실제 μ·V를 사용한다.
- `U=μ−lambda*V`: lambda≥0의 가상 효용. 동률 허용오차를 지정하고 A도 후보에 남긴다. lambda는 무차원 출력의 척도에 의존한다.
- 기하학 좌표: `(ea, eadded)`를 같은 단위·축으로 사용한다. 후단 함수는 효과 후보에서 두 좌표를 사용하고 조절 후보에서 ea만 사용한다. 조절 효과는 이미 ea 분포에 포함되어 있으므로 기하학을 조절의 독립 인과 분해로 읽지 않는다.
- `m(e)=E_W[F|e]`: 후단 W1,W2,WF를 곱 적분한 조건부 평균. 전체 variance는 Var(m)+E Var(F|e)로 계산한다. `grad_m`와 노출 covariance의 투영은 첫 항의 국소 근사다.
- 타원: 노출의 중심±1 covariance 표준편차 도형. 정규분포 가정·확률 포함률·평균의 신뢰구간이 아니다. A의 추가 노출은 항상 0이라 퇴화한 선으로 표시한다.
- 각 CSV·JSON·그림의 정확한 행 수·설정과 원본 해시는 분석 결과의 `settings.json`, `verification.json`, 보고서의 재현 표에 기록한다.
- `summaries`: 주 격자의 방향 집계·세 seed의 q 경계 보간·후보 세 종류의 효용 구간을 저장한다. `report_data.inserts`: 저장된 CSV의 표와 실제 함수 줄·소스 해시를 생성한다.
- `report_source.md`는 본문의 정본이며 결과 `report.md`는 수치표가 삽입된 생성물이다. `visual_check.py`의 색각 모사는 RGB 근사로 실제 모든 색각 상태를 대표하지 않는다.
