> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수·변수와 검증 대상

- `F0`, `F1`: 같은 외생 확률공간에서 정의한 고정 A량의 추가 전후 최종 반응. 높을수록 유리하고 유한한 2차 모멘트를 갖는다.
- `delta=F1-F0`, `dm=E[delta]`, `vdelta=Var(delta)`, `cov=Cov(F0,delta)`.
- `margin=-(vdelta+2*cov)=Var(F0)-Var(F1)`. 양수이면 variance 감소다.
- `kappa=-cov/Var(F0)`, `residual_var=vdelta-cov**2/Var(F0)`, `residual_ratio=residual_var/Var(F0)`. 출력 변화의 L² 투영에 대한 재표현이며 실제 PK 조절 β나 추가 후보 제조 q를 추정한 값이 아니다.
- `block_change`: 추가 전후 기존 좌표 기여의 variance 차이. 고정 블록 식에서 생략될 수 있는 항이다.
- `Cascade`: 결정론적 3층 전방 함수와 주입 잡음 좌표, 각 차원 및 도함수. ε는 pre-activation에 각각 한 번 주입한다.
- `noise_gradient`: `(epsilon_c,epsilon_t,epsilon_f)`에 대한 최종 출력의 총 도함수. 층 종속 pre-activation을 모두 독립 제어 좌표처럼 다시 chain rule에 곱하지 않는다.
- `dose_gradient`: h에 대한 도함수. 일반적으로 `noise_gradient`와 차원도 역할도 다르다.
- `deterministic_stack`: 잡음 없는 `(a_c,a_t,a_f)`의 h에 대한 세로 결합 Jacobian. 출력 variance의 역변환으로 사용하지 않는다.
- `finite_gradient`: 각 독립 입력 좌표에 대한 중앙 차분 검증.
- `figure_connections.csv`: Figure 1·6·7의 기존 설정별 평균 차이·variance 차이·출력 변화 항과 재표현. Figure 6은 기존 함수의 96점 곱 적분, Figure 7은 기존 CSV의 seed 261029 모멘트를 사용한다. 확률 분포·표본 수·측정값을 새로 추정하지 않는다.
- `verification.json`: 모든 수치 검증 결과, 사용한 코드·입력의 SHA-256과 최소 반례. 문헌 그래프를 정량 입력으로 사용하지 않는다.
