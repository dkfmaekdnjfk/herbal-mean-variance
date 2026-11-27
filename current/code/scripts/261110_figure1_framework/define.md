# Figure 1의 표기

- a의 H, C, T, F는 고정한 본초별 투여량, 성분별 함량, 표적 활성, 최종 약리 반응이다. 실선은 가능한 전달 관계, 점선은 조건에 따라 변하는 요인이 들어오는 층을 표시한다. 가중치나 부호를 부여하지 않는다. Pathway 1과 Pathway 2는 두 표적을 통해 F에 도달하는 예시 경로다.
- b의 x·y좌표는 각각 두 가상 경로의 효과다. `MEANS`는 행마다 설정 1과 2의 가상 mean 좌표를 정의한다. 검은 화살표는 설정 1의 mean에서 설정 2의 mean으로 이어진다. 두 설정은 개념적 비교를 위한 것이며, 특정 투여량이나 본초 추가 전후를 지정하지 않는다.
- `CORRELATIONS`는 열마다 쓰는 가상 상관계수다. 두 경로의 주변 SD를 동일하게 고정하고 covariance 부호만 바꿨다. 원과 사각형은 mean 점, 타원은 가상 covariance contour다. 표본이나 신뢰구간은 표시하지 않는다.
- `draw_pathways()`는 a의 층과 연결을, `draw_joint_case()`는 mean 이동과 covariance를, `draw_signal_noise()`는 2행 × 3열의 공통 좌표와 라벨을 그린다. `WIDTH_MM`, `HEIGHT_MM`은 PDF 출력 치수이고 `OUTPUT`은 파일 위치다.
