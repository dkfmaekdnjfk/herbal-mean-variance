> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 함수와 변수

- `load_model`: 원래 모형 모듈을 고유 이름으로 불러온다. 원식을 복제하지 않는다.
- `fingerprints`: 원래 모형·그림 코드·도판 세 파일·이론 대입표의 SHA-256을 반환한다.
- `audit`: 96×96 Gauss–Legendre 적분으로 기존 두 설정의 입력·출력 모멘트를 대조한다. 48점 결과도 비교한다.
- `strength`: 추출 0.8, 민감도 조절 1.0. 도판의 실제 설정이다.
- `q`: 독립 균등 변수 η의 계수이며 추출 0.12·조절 0.08이다. SD는 q/√3이고 Figure 7 후보의 SD q와 다르다.
- `b`: 0에서 1로 바꾸는 무차원 추가량. 기존 H량은 고정한다.
- `X`, `eta`: 서로 독립인 균등 [−1,1] 조건. 같은 외생 조건에서 추가 전후를 평가한다.
- `mean_before/after`, `variance_before/after`, `variance_ratio`: 분포 전체의 모멘트이며 η=0 그림 선의 값과 구별한다.
- `var_delta`, `cov_base_delta`: 같은 외생 조건에서 전체 추가 변화 Δ와 기존 반응의 정확한 variance 항등식을 검산하는 항이다.
- `old_block_change_input`: 입력 단계 H 기여 variance의 추가 전후 차이. 추출에서는 0, 민감도 조절에서는 음수다.
