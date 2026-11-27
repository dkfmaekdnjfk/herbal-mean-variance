> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 입력과 함수

- `ROOT`, `OUT`: 프로젝트와 별도 출력 폴더.
- `load_inputs`, `unique`: 기존 12개 Shi 조건, Chen 네 군과 기존 대비, Li 배합 6–9와 기존 배경 대비를 읽고 고유 행을 확인한다.
- `main_figure`: Shi 전체 농도, Li cTnI 평균·SD와 24개 대비 보정 구간, Chen 개별 구간을 그린다.
- `supplement`: 선택된 Shi 네 조건, Chen 군별 평균·SD와 동일 대비의 16개 family Bonferroni 구간을 그린다.
- `contrast(ax, adjusted)`: 기존 JSON의 추정치 및 기존 개별 또는 보정 구간을 표시한다. 저장된 Evo 증가 대비만 부호와 구간 양 끝을 뒤집어 제거 대비로 바꾼다. 계산이나 검정을 추가하지 않는다.
- `save`: 고정 물리 크기 PDF·SVG·300 dpi PNG를 저장한다.
