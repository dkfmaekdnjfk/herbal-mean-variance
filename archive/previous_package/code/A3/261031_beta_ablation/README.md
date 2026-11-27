> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# β_max 단독 제거: 같은 α·후보 변동에서 평균·variance·선택

기존 Figure 7 모형의 공유 흡수 Y 감쇠 항만 바꾼다. 같은 기존 A량·후보량·α·q·ρ·외생 적분점을 유지한 채 β_max=0과 .8을 비교한다. 모형과 모멘트·선택 계산은 261029_multilayer_candidates의 실제 함수를 import하여 사용한다. 원본 함수의 본체를 다시 작성하지 않는다.

## 실행

프로젝트 루트, Python 3·NumPy·SciPy가 필요하다.

    python3 code/scripts/261031_beta_ablation/run_beta_ablation.py
    python3 code/scripts/261031_beta_ablation/summarize.py
    python3 code/scripts/261031_beta_ablation/verify.py
    python3 code/scripts/261031_beta_ablation/build_report.py

출력은 results/final/261031_beta_ablation/이다. 기존 Figure 7 결과에는 쓰지 않는다. 최초 실행 전에 DESIGN.md에 질문·조건·판정을 정했고, settings.json은 첫 적분 전에 저장한다.

## 구조

- shared.py: 기존 모형·모멘트·효용 함수를 불러오고 조건·입출력·동률 처리를 정의한다.
- run_beta_ablation.py: 전체 α·ρ·q에서 대응 모멘트와 β 차분, 별도 후보 선택을 계산한다. 같은 β 조건에서 A·효과 후보·조절 후보를 비교한다.
- summarize.py: 모든 조건의 방향·크기·공동 성립·q 층별 분포와 선택 차이를 요약한다.
- verify.py: 기존 β=.8 결과 일치, null 대조, 전 행 항등식·선택 경계와 독립 적분·seed 대조를 확인한다.
- build_report.py: 저장된 표와 검증 결과로 해설·대표값·재현 절차를 작성한다.

## 읽기

α는 단순히 평균만 움직이는 모수가 아니다. 흡수식 R_A=(1−αp)R_pre+αp에서 기존 변동도 압축한다. β_max=0에서도 이 관계는 남는다. 따라서 이번 제거는 모든 조절 제거가 아니라 공유 Y의 명시적 감쇠 항 제거다. 실제 본초·환자 모수를 적합하지 않은 가상 모형 안의 대조다.

세 후보 중 효용이 같은 후보는 함께 기록하며, λ 경계에서도 동률이다. 각 β 비교는 서로 다른 가상 구조에서 같은 세 후보를 비교하는 것이며, β=0·.8의 조절 후보를 동시에 선택 집합에 넣지 않는다.
