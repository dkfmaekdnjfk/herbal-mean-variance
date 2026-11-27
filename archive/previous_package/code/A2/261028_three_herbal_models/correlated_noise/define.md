> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

- `rho`: X와 추가 잡음 η의 Pearson 상관계수. q>0에서 X와 qη의 상관도 같다. q=0에서는 qη가 상수이므로 그 상관은 정의되지 않는다.
- `q`: B의 추가 입력 qη의 진폭, SD=q/√3. q와 η의 주변분포는 고정해 ρ에 따른 관계를 비교한다.
- `joint_moments`: X·η가 독립인 균등분포와 η=sign(ρ)X인 분포를 각각 1−|ρ|, |ρ| 확률로 혼합해 주어진 ρ의 결합분포를 정의하고 최종 출력 평균과 variance를 적분한다. 각 주변분포는 균등분포[-1,1]이다. 같은 ρ를 갖는 다른 결합분포의 결과는 보장하지 않는다.
- `calc`: H, H+B, H+C를 비교하고 포화식·기존 보완 관계 제거 대조·선형 접선의 평균과 variance를 저장한다. H+C의 추가 잡음은 원래의 독립 분포이며 후보 간 동일 조건 분포는 X를 뜻한다.
- `increment_lower_bound`: X·η가 각각 [-1,1]에서 가능한 B 직접 입력의 하한. 완전 상관 경계에서는 결합 지지집합보다 넓은 범위의 보수적 하한이다. 민감도 조절로 바뀐 H의 입력은 이 항에 포함하지 않는다.
