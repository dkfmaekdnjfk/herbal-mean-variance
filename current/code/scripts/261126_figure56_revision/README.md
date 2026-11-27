# Figure 5·6 표시와 원고 설명 수정

261126 원고의 Figure 5·6에서 계산 대상, 비교 단위와 영역별 집계를 명확히 한다. 수정 전 원고·그림·코드는 커밋 `18d2540c`에 보존했다.

## 입력과 실행

- `figure5.py`: `../261029_lianhua_figure4/figure.py`를 바탕으로 기존 `results/final/261018_lianhua_pair/` CSV를 읽는다. 40개 batch, 후보를 제외한 성분 5종의 표준화 함량이 가까운 batch 26쌍과 반대 방향 변화의 8쌍을 유지한다.
- `figure6.py`: `../261111_cnki_fig6/run_main_v15.py`를 바탕으로 같은 폴더의 `data.py`와 `run_main_overview.py`를 사용한다. 기존 263개 점의 좌표·본초 색·A 용량 표시를 유지한다.
- 실행: `python3 code/scripts/261126_figure56_revision/figure5.py`, `python3 code/scripts/261126_figure56_revision/figure6.py`.
- 출력: `obsidian/99_Assets/figures/manuscript_261126/`의 Figure 5·6 PNG·SVG 및 `validation.json`. Word·PDF와 중복 데이터 파일은 생성하지 않는다.

## 표시 변경과 검증

Figure 5b의 합산 대상을 축에 명시하고, c의 A–B 약칭을 Candidate pair로 바꾸었다. d의 범례를 해당 패널 위로 옮기고 S17–S24, 차이 0의 기준선을 표시했다. Figure 6는 각 패널의 비교 쌍 수와 지표 수를 곱셈으로 연결하고 전체 점 수·기준선 위 점 수를 표시했다. 선택안이었던 개별 점 추가 표시는 적용하지 않았다.

`_figstyle.py`의 기존 색상과 기호를 유지했다. 출력 크기는 Figure 5가 183×165 mm, Figure 6가 183×247 mm다. Figure 5는 축 10 pt·눈금과 범례 9 pt·하단 출처 8 pt, Figure 6는 패널 문자 12 pt·제목과 축 10 pt·범례와 집계 9 pt를 유지했다. `validation.py`는 263개 점의 모든 필드를 이전 CSV와 대조하고 글자의 출력 경계·폰트 크기를 기록한다. 두 PNG를 열어 범례, 축, 집계와 패널 간 간격을 확인했다. 원고의 Results와 캡션에 계산 기준과 상세 조건을 연결했다.
