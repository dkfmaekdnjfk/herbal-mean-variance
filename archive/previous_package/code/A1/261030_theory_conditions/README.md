> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Figure 2 성립 조건과 Appendix A 교정 검증

같은 A량의 추가 전후 출력에 대한 정확한 variance 항등식, 기존 블록 변화가 있는 국소 식, 층별 잡음의 순방향 Jacobian을 검증한다. 기존 생물학 모형·수치표·이미지를 수정하지 않는다.

```sh
python3 code/scripts/261030_theory_conditions/verify.py
```

Python 3·NumPy를 사용한다. 출력은 `results/final/261030_theory_conditions/verification.json`과 `figure_connections.csv`다. 새 도판은 생성하지 않는다. 일반 명제의 증명은 `obsidian/01_Paper/Theory_MeanVariance.md`, 감사 판정·Figure 2 패널 구상은 `obsidian/06_Plans/PLAN 261030 Figure 2 성립 조건과 교수 초안 교정안.md`를 따른다.

- `cascade.py`: 임의의 3층 sigmoid cascade에서 투입량과 각 층의 독립 주입 좌표에 대한 도함수를 각각 계산하고 중앙 차분과 대조한다. 층 사이 covariance는 허용한다.
- `verify.py`: 유계 비포화 구성, Figure 1의 세 가법 예, Figure 6의 기존 함수를 사용한 적분·차분, Figure 7의 저장된 모멘트 및 감사 표현의 최소 반례를 확인한다.
- `define.md`: 새 기호·입출력·검증 범위.

기존 `260910c_pullback_audit`의 오류 판정과 기존 모형들을 참조하되 해당 파일의 본체인 40만 점 Monte Carlo·출력 루프를 재작성하지 않는다. 이번 본체는 도함수 대조·정확한 유계 구성·기존 모멘트의 새 식 대응으로 달라 새로 작성했다. Figure 6은 원래 `quadrature`·`components`·`response` 함수를 직접 불러 재사용한다. 독립 수치 검증은 증명이나 실제 생물학적 근거를 대신하지 않는다.
