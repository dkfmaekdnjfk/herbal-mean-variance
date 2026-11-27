> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Figure 6 원고 연결 검산

기존 Figure 6의 실제 설정을 원래 `261028_three_herbal_models/model.py`로 다시 평가하여 원고의 모멘트·해석을 검산한다. 새 모형이나 격자를 만들지 않고 기존 도판도 다시 그리지 않는다. `define.md`에 변수와 함수를 기록한다.

프로젝트 루트에서 `python3 code/scripts/261030_figure6_manuscript/verify.py`를 실행한다. NumPy가 필요하다. 결과는 `results/final/261030_figure6_manuscript/moments.csv` 및 `verification.json`이다. 원래 이론 대입표 11행 전체를 읽고 Figure 6의 네 행과 대조한다. 원래 모형·도판 코드·PNG/PDF/SVG·대입표의 실행 전후 SHA-256을 비교한다.

원고 정본: `obsidian/01_Paper/Results_MeanVariance.md#figure6-results`, `Methods_MeanVariance.md#figure6-methods`, `Methods_Figure6_Biological_Relations.md`. 기존 도판은 `results/final/261029_case_figures/figure6.*`를 그대로 참조한다. 현재 본문 Figure 7은 `261029_multilayer_candidates` 결과이며 이전 `261029_case_figures/figure7.*`와 구별한다.
