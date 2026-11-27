> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

- `figure6`: 추출 입력, B 추가 전후 H 민감도, 두 사례의 X별 포화 반응. 선은 η=0, 띠는 η 지지범위.
- `figure7`: 기존 추출 격자의 평균, variance 비, 선형 입력과 비선형 출력의 조건 영역, q·λ별 후보 효용 선택. c는 모든 101×121 격자, a·b는 사후 선택 g=0.8·0.2에서 q≤0.36의 73조건, d는 g=0.8에서 q 73개와 λ 361개다.
- `X`: 가상 조건, 사례별 무차원 균등 [−1,1]. `eta`: 독립 균등 [−1,1]의 B 변동. `g`: 가상 보완 강도. `q`: B 변동 진폭; SD=q/√3.
- `b`: 무차원 B 추가량, H 양 고정. `K`: 포화 입력 상수; 각 variance 비는 해당 K의 H를 분모로 사용. `f=z/(K+z)`, `U=E[f]−100Var(f)`.
- `C`: 가상 직접 효과 중심 후보; q=0.12 고정. 각 g에 대해 B·C와 H는 같은 X 분포.
- `verify.py`: 기존 12,221 격자 키·불리언 결과 및 선형 입력 경계 전체, 다섯 대표 격자점과 Figure 6 대표값의 96점 적분, 후보 선택 경계·H 지배를 검증.
