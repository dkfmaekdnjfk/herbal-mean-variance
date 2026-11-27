> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# LHQWC 후보 성분쌍의 동일 분할 비교

기존 `261101_lianhua_selection`에서 저장한 전체 성분쌍의 기여를 읽는다. 모델 학습·분할 생성·기존 분석 재실행은 하지 않는다. 원본 결과는 보존한다.

## 목적

기존 후보 forsythoside A–isochlorogenic acid B와 새 후보 rutin–phillyrin, rutin–caffeic acid를 선정 여부와 무관하게 같은 train/test 분할에서 비교한다. 기존 `candidate_summary.csv`는 후보로 선정된 분할에 조건부인 요약이므로, 그 표의 100% 음수 유지가 전체 분할에서도 성립하는지와 후보 간 크기 차이를 별도로 확인한다.

## 실행

프로젝트 루트에서 NumPy·pandas를 갖춘 Python으로 실행한다.

```sh
python3 code/scripts/261112_lianhua_candidate_comparison/compare.py
python3 code/scripts/261112_lianhua_candidate_comparison/sign_audit.py
```

새 결과 경로는 `results/final/261112_lianhua_candidate_comparison/`이다. 이미 있으면 중단한다. `DESIGN.md`는 실행 전에 작성한 비교 기준이며, 실행 결과에 코드·설계·입력 해시를 보존한다.

## 파일

- `compare.py`: 기존 표의 완전성·항등식 점검, 전체 21쌍 요약, 후보 3쌍의 대응 비교 및 S40 위치별 요약.
- `DESIGN.md`: 평가 대상·기준·해석 범위.
- `sign_audit.py`: 저장된 coefficients의 곱과 train/test 함량 covariance로 후보별 방향 유지·변경을 대조한다.

기존 `summarize.py`의 분위수 요약을 import해 재사용한다. 새 핵심 로직은 후보별 같은 분할의 대응 비교이며 원래의 선정 조건부 요약과 다르다.
