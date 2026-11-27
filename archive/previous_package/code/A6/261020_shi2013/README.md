> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Shi2013의 개별 농도 변화와 두 성분 동시 변화

AGS 세포의 세포주기 비율을 측정한 공식 보충 Table 1에서, 한 성분을 고정한 변화와 두 성분을 함께 바꾼 변화를 비교한다. IL-8 그래프는 정량 입력으로 사용하지 않는다.

## 실행

```sh
<local-path-omitted> code/scripts/261020_shi2013/run_shi2013.py
```

입력은 `obsidian/99_Assets/papers/261020_shi2013/1-s2.0-S002432051300533X-mmc1.doc`다. `textutil`이 출력한 숫자와 행 이름을 함께 읽고 보존 파일의 SHA-256과 농도 순서를 확인한다. 출력은 `results/final/261020_shi2013/`다. 기존 출력은 덮어쓰지 않으며 `--output`으로 다른 경로를 지정할 수 있다. Python 표준 라이브러리만 사용한다.

## 비교 범위

- Berberine 6개 농도에서 고를 수 있는 구간 15개, evodiamine 0·45 μM, 반응 3종을 모두 다룬다. 반응 3종은 같은 세포 집단을 나눈 비율이며 독립 반복이 아니다.
- 각 사각형의 대각 방향 2개를 비교한다. 총 90개 동시 변화와 108개 개별 농도 변화를 출력한다. 반대 방향으로 읽으면 부호만 바뀌므로 별도 사례로 중복 계산하지 않는다.
- 같은 출발점의 개별 변화 2개와 실제 동시 변화를 비교한다. 순서별 차이의 정확한 합도 별도로 보존한다. 순서에 따른 분해는 실측한 시간 경로가 아니며 상쇄 기전의 독립 증명이 아니다.
- `joint_smaller_than_both`는 두 개별 변화가 반대 부호이고 남는 차이의 절댓값이 각 개별 변화보다 모두 작은 경우다. 균형 잡힌 감소를 찾는 수치 조건일 뿐, 다른 부분 상쇄를 폐기하거나 통계적 동등성을 판정하는 기준이 아니다.
- 농도 구간의 반응 차이를 농도 차이로 나눈 유한 차분을 함께 저장한다. 구간 내부의 미분이나 미측정 반응을 추정하지 않는다.
- 소수 둘째 자리의 반올림 범위만 별도로 확인한다. 반올림 점검은 반복 오차를 대신하지 않는다. 반복 수·SD·SE는 만들지 않는다.

## 산출물

`published_table.json`은 출판표 12행·36값, `axis_changes.json`은 개별 변화, `comparisons.json`은 모든 사각형과 두 방향의 비교, `summary.json`은 반응·방향별 요약, `all_comparisons.md`는 전체 45행의 읽기용 표다. `source_metadata.json`에 출처와 단위를 기록한다.

## 검증

```sh
<local-path-omitted> -m unittest discover -s code/scripts/261020_shi2013 -p 'test_*.py'
```

핵심 계산은 `Decimal`로 수행한다. 별도 테스트는 전체 36값을 화면 확인한 전사값과 대조하고, 모든 비교를 독립적인 정수 단위 가중치 합으로 재계산한다.

구현 참고: `261020_berberine_evodiamine`의 공통 출발점·interaction 해석을 참고했다. 원본의 PDF 추출·Welch 구간·고정 2×2 가중치 코드는 사용하지 않는다. 이번 본체는 DOC의 6×2 표 추출, 전체 구간 열거, 두 순서의 유한 변화 비교이므로 새로 구현했다.
