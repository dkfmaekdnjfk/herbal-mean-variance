> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수·변수·입출력 정의

## 기존 모형의 정본

261029_multilayer_candidates/model.py의 Config·evaluate, analyze.py의 BASE·sobol·moments·statistics·utility_intervals를 직접 사용한다. 독립 구적법은 같은 폴더 verify.py의 quadrature를 호출한다. 모델 식과 상수의 별도 복제는 만들지 않는다.

## 조건

- α=uptake_max: 0·.25·.5·.75. 기존 흡수율의 남은 범위를 후보 노출에 따라 채우는 관계다. 평균과 민감도를 함께 바꿀 수 있다.
- β_max: 0·.8. R_pre의 공유 Y 항에 곱하는 1−β_max p(d)의 감쇠 정도다.
- q: 추가 후보 제조 성분의 SD. 기존 0–.28의 57개 값을 전부 유지한다. 평균 성분량은 .5다.
- ρ: 공유 흡수 Y 적재량. 0·.7·1이며 조절 전 흡수율의 상관은 ρ²이다.
- s=.19, 기존 A량=1, 후보량=1. 이전 원고의 사후 선정 단면을 재사용하며 새로 최적화한 설정이 아니다.
- input: 후단 포화 직전 G. K3·K05: F=G/(K+G), K=3·.5. 각 variance 비는 같은 반응·조건의 A에 대한 비다.
- primary seed=261029, 2^15점. 대표 q=.05·.28에서 seed=261030·261031의 2^17점 반복을 별도로 저장한다. 실제 생물학적 n이나 신뢰구간이 아니다.

## 함수

- config: 기존 Config를 dataclasses.replace로 바꾸며 새 경로를 추가하지 않는다.
- run_grid: 모든 q·ρ·α·β에 대해 모멘트·대응 차분과 효용 상한을 계산한다. β와 무관한 A·효과 후보를 캐시하되 모든 결과 행은 저장한다.
- envelope: 기존 utility_intervals를 호출하고 완전히 같은 효용 곡선을 가진 후보도 winners에 함께 기록한다.
- compare_envelopes: β=0과 .8의 모든 λ 구간을 겹쳐 선택 변화 구간을 기록한다.
- summary: β=.8−0의 평균·variance 방향과 크기 및 A 대비 공동 성립을 요약한다.

## 출력 필드

- mean_a·var_a: 같은 α·ρ·q 반응의 기존 A 기준. α·q·β가 A를 바꾸지 않음을 검증한다.
- mean_off/on·var_off/on: 조절 후보의 β=0/.8 모멘트.
- delta_mean_beta·delta_var_beta: on−off. 추가 전후 A 대비 차이와 구분한다.
- ratio_on_off: V_on/V_off. ratio_off_a·ratio_on_a: 각 V/V_A.
- var_beta_change·cov_off_beta_change: 같은 외생점에서 Δβ=F_on−F_off의 variance와 Cov(F_off,Δβ). ΔV=Var(Δβ)+2Cov(F_off,Δβ)를 검산한다.
- joint_off/on: 평균≥A−10⁻⁷이면서 variance<A−10⁻⁷인지. 표의 방향·크기는 이 판정과 별도로 전부 보존한다.
- winners: 열린 λ 구간에서 최대 μ−λV를 주는 후보 집합. 동일한 μ·V인 후보는 |로 함께 기록한다. finite 경계는 동률이다.
- choice_changes: 두 구조에서 선택 집합이 달라지는 모든 λ 구간. 구간 길이를 임의의 선택 확률로 해석하지 않는다.
- q_strata: 정렬한 q를 19개씩 나눈 세 집단. β 전후 추가 배합의 총 명목량은 2, 기준 A 단독은 1이다. 총량은 β 전후에 같으므로 실제 바뀐 q·α·ρ 조건을 층화한다.

## 파일

settings.json: 실행 전 조건·원본 해시. moments.csv: 세 후보·세 반응 전체.
beta_contrasts.csv: 모든 조건의 β 차분. choice_intervals.csv·choice_changes.csv: 전체 λ≥0 선택.
layer_moments.csv: 대표 q의 단계별 모멘트. repeat_contrasts.csv·repeat_choices.csv: 별도 seed 대표값.
direction_sizes.csv·q_strata.csv: 방향·크기·공동 성립 집계. choice_case_summary.csv·choice_summary.csv: 조건별·층별 선택 차이.
delta_histograms.csv: 각 α·ρ·반응·β 차분 지표의 전체 57값을 8개 동일 폭 구간으로 나눈 histogram 원표. 상수인 null 조건은 한 개의 점 구간이다. 마지막 구간만 오른쪽 끝을 포함한다.
representatives.csv: 사전에 지정한 q=.05·.28, ρ=1의 입력·출력값.
verification.json: 전 행·환원·기존값·독립 적분·해시 검증. report.md: 수치표와 해석.
