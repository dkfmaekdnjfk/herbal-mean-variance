> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 실행 전 비교 기준

작성일: 2026-11-12. 기존 연구의 후보·선정 조건부 결과를 알고 정한 후속 기술 비교다. 새 외부 검증 또는 사전등록으로 부르지 않는다.

## 비교 질문

동일한 ridge model과 동일한 test batch에서 후보 성분쌍이 predicted potency variance에 더하는 교차항의 크기와 방향은 어떻게 다른가? 선정 빈도가 가장 높은 기존 후보와 새 후보의 우선순위가 같은가?

## 보존과 입력

기존 `results/final/261101_lianhua_selection/`의 `pair_terms.csv` 84,000행, `split_evaluations.csv` 4,000행, `pair_definitions.csv` 21행, `candidate_summary.csv`, `analysis_plan.json`, `analysis_metadata.json`, `partitions.json`, `verification.json`을 읽고 해시를 남긴다. 원문 전문과 보충 숫자표는 기존 `source_record.json`의 경로·해시로 대조한다. 새 fit, bootstrap, 분할 생성은 없다.

전체 저장표를 읽어 시나리오별 완전성을 확인한다. 이번 후보 비교는 원래 batch 40개 전체의 20/20 분할 1,000개와 방향 교환을 합한 2,000회(`all_40`)를 사용한다. 기존 S40 제외 결과는 변경하지 않으며 이번 비교를 위해 제외 분석을 추가하지 않는다. S40가 train/test 어느 쪽에 있는지만 원래 40개 자료 내에서 구분한다.

## 계산·보고 기준

1. 성분쌍 21개 모두에 대해 전체 분할의 train/test 교차항 `2 beta_i beta_j Cov(c_i,c_j)` 음수·0·양수 횟수, 중앙값·2.5/97.5 분위수, train 음수에서 test 음수로 유지되는 횟수와 분모를 기록한다.
2. 주요 비교는 기존 후보(인덱스 13), rutin–phillyrin(7), rutin–caffeic acid(10). 전체 분할을 동일한 순서로 대응시킨다. `term_test(A)-term_test(B)<0`이면 A의 교차항이 더 작다. 모두 양수인 분할에서 더 작다는 것과 실제 음의 항이라는 것을 구분한다. 음수·양수 조합별 빈도를 함께 기록한다.
3. 단위가 있는 교차항과 함께 `term_test / test_diagonal_sum`을 보고한다. 분모는 같은 분할에서 성분 7종의 `beta_i^2 Var(c_i)` 합이다. 후보별 분모가 같아 비교가 가능하다. 이는 model의 covariance 항을 공통 규모에 대비한 값이며, 실제 본초 추가에 따른 variance 감소율이나 성분쌍 내부 variance 비가 아니다.
4. 기존 선정 빈도·선정된 분할에서의 음수 유지와 전체 분할에서의 결과를 나란히 둔다. 전체 21쌍의 합, predicted/observed variance와 prediction error는 기존 `split_evaluations.csv`·`summary.json`을 연결한다. 후보 항이 음수라는 사실로 전체 21쌍 합의 부호를 대신하지 않는다.
5. 후보 순위는 음수 유지 빈도와 대응 교차항 크기를 함께 판단한다. 임의 가중 점수·성공 임계값은 만들지 않는다. 모든 분할을 독립 실험으로 간주하는 p-value 또는 신뢰구간은 계산하지 않는다. 분위수는 분할별 결과의 기술 범위다.

## 검증

분할·방향·성분쌍의 중복/누락, 전체 21쌍 합과 기존 저장 합, 기존 고정 후보 항과 새 추출값, 선정 조건부 횟수와 기존 표의 일치, 후보 간 대응 분할 일치, 입력 해시 불변을 확인한다. 코드에 fit 호출이 없는지 점검한다.

## 논문에 더하는 내용

학습 자료에서 크게 보였던 상쇄와, 학습에 쓰지 않은 batch에서도 유지되는 상쇄를 구별해 실제 성분 조성·반응 비교를 우선할 후보를 구체화한다. 같은 자료의 반복 분할이므로 새로운 독립 자료에서의 재현으로 해석하지 않는다. 성분쌍 비교 결과는 Figure 5의 LHQWC 해설에 해당하며 Figure 6의 본초 추가 실험 제작과 분리한다.
