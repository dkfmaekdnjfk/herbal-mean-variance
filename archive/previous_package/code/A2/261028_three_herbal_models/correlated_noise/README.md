> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# X와 관련된 추가 변동의 가상 비교

기존 `../model.py`를 재사용한다. 동일 균등분포의 X·η를 독립/η=±X의 혼합으로 구성해 주변분포와 추가 변동 진폭 q를 유지하고 상관계수 ρ를 바꾼다. 기존 보완 항과 새 X 관련 기여를 구분하며, 관측한 생물학적 상관이 아니다. 기존 연구 보고서와 `results/final/261028_correlated_noise/correlation_grid.csv`에 결과를 보존한다. b=1·K=1·g=1, λ=100, q 0–0.6의 61값과 ρ −1–1의 41값을 사용한다. H+C의 기존 독립 잡음은 유지한다.

프로젝트 루트에서 `python3 code/scripts/261028_three_herbal_models/correlated_noise/analyze.py` 후 `python3 code/scripts/261028_three_herbal_models/correlated_noise/verify.py`. 전자는 결과 CSV를 갱신하고 후자는 읽기 전용이다. 48점 적분과 선택한 조건의 96점 대조, 독립 원모형·추출 및 민감도 조절의 선형식 전 행 대조를 한다. 두 극단은 완전 상관의 설명용 경계다. q=0에서는 ρ가 결과에 영향을 주지 않는다.
