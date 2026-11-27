> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 정의

- `Case`: 사례별 식의 이름과 가상 기울기(`signal`), 추가 잡음 크기(`noise`), B 평균 기여(`direct`).
- `quadrature(n)`: X·η의 독립 균등분포에 대한 점과 정규화된 가중치.
- `components(case,b,x,eta,strength,noise_mult,neutral)`: 기존 H와 추가 성분의 기능 입력. `neutral=True`는 B의 반대 X 기여 또는 B에 의한 H 민감도 변화를 제거하며 입력 평균을 유지하는 모형 대조다.
- `response(z,K,linear)`: 포화 출력 z/(K+z), 또는 z=1에서 접선. 선형 접선은 외삽 값이 생길 수 있는 수학적 대조다.
- `evaluate`: 동일 확률분포에 걸친 출력 평균·variance 및 입력 평균·variance.
- `competitor`: 같은 H에 직접 효과 중심 가상 후보 C를 b=1만큼 추가한 비교.
- `strength`: 반대 X 기여 또는 민감도 조절 강도 배수. `noise_mult`: 추가 독립 잡음 배수. `K`: 가정한 포화 입력 상수.
- `b`: 무차원 추가량, H의 양은 고정. `lambda_`: 평균과 출력 variance의 상대 가중치로 출력 단위에 의존.

- `STRENGTH`: B의 반대 기여 또는 H 민감도 조절 강도의 101개 배수(0–2). 사례별 의미가 다르다.
- `NOISE`: 추가 입력 변동 `qη`의 q 121개(0–0.6); X·η는 기존 모형의 독립 균등분포.
- `model_grid`: 고정 b=1, K=1에서 평균·variance 및 λ=100의 H/H+B/H+C 선택을 계산. 각 행은 하나의 가상 조건이다.
- `continuous_boundary`: 지정한 보완 강도에서 q=0–0.6의 variance 동등 경계를 이분법으로 계산; `beyond-grid`는 해당 범위의 경계 미발견.
- `B_increment_min`: 48점 적분 지점의 최소 B 입력 기여. 양의 기여라는 제약은 설정하지 않았으며 그림 점선은 이상적인 전 범위의 0 경계를 나타낸다.

- `render_existing.load` / `main`: 저장된 세 CSV의 각 행을 읽어 필요한 수치·불리언 필드를 변환하고 원래 plotting 함수로 Figure 1–3만 다시 생성한다. 모형 계산과 CSV 수정은 수행하지 않는다.
