> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 가상 다층 모형의 고정 가정 검토

`PLAN 261103 수학 모형의 모수 설정과 민감도 검토`에서 남긴 함수·계수·외생 분포의 영향을 확인한다. 기존 q–s 및 α–ρ–β 계산은 다시 실행하지 않고 저장된 결과를 기준으로 사용한다. 새 비교만 별도 폴더에 기록한다.

## 구조와 실행

- `DESIGN.md`: 실행 전 질문·변경 범위·완료 기준.
- `model.py`: `261029_multilayer_candidates/model.py`를 복사한 뒤 노출 조절 함수의 Hill exponent만 추가했다. 기존 함수·상수·경로를 보존하며 exponent=1에서 원본과 일치한다.
- `run_analysis.py`: 기존 함수·통계 계산을 재사용하여 고정 가정의 영향과 같은 후보의 β 제거 대조를 저장한다.
- `summarize.py`: 저장된 새 계산과 기존 기준 결과를 연결해 성립 범위와 경계 변화를 기술한다.
- `verify.py`: 유계 이산분포의 정확한 합산 및 후속 noise 항등식을 대조한다.
- `verify_simple_relations.py`: 기존 Figure 3 결과의 입력 variance 비를 해석식과 대조한다. 새 적분은 없다.

프로젝트 루트에서 NumPy·pandas·SciPy가 있는 Python으로 실행한다. 출력이 이미 있으면 분석은 중단한다.

```sh
python3 code/scripts/261112_model_assumptions/run_analysis.py
python3 code/scripts/261112_model_assumptions/summarize.py
python3 code/scripts/261112_model_assumptions/verify.py
python3 code/scripts/261112_model_assumptions/verify_simple_relations.py
```

출력: `results/final/261112_model_assumptions/`. 기존 그림과 원고는 이 실행기로 변경하지 않는다.
