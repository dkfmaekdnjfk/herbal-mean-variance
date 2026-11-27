# Figure 1. H–C–T–F와 Signal·Noise

프로젝트 루트에서 `python3 code/scripts/261110_figure1_framework/plot.py`로 재생성한다. Matplotlib과 [공통 스타일](../FIGURE_STYLE.md)을 사용한다. [표기와 가상 설정](define.md) · [통합 플랜](<../../../obsidian/06_Plans/PLAN 261110 교수님 이론과 본초 추가 연구의 통합 원고 구성.md>)

[PDF](../../../results/final/261110_figure1_framework/figure1.pdf) · [SVG](../../../results/final/261110_figure1_framework/figure1.svg) · [PNG](../../../results/final/261110_figure1_framework/figure1.png)

## 설계 근거

- [교수님 ISAMS 발표](../../../references/pf/isams2025_presentation_ChangEop_Kim.pdf) 7–12쪽의 H–C–T–F model과 19쪽의 Signal·Noise 2×3 분류를 한 장에 배치했다. 20–21쪽은 mean 효과와 covariance의 원인이 서로 다른 과정에서 생길 수 있다는 가상 예다. 개별 노드와 경로는 논문용으로 단순화했다.
- [Lee et al. (2019), Biomolecules 9, 362](https://doi.org/10.3390/biom9080362)의 Figure 1, 캡션과 관련 Methods §2.2–2.4는 a의 단계별 직접 라벨을 참고하는 데 사용했다. Lee의 흐름은 연구 절차이고 a의 실선은 약리 model의 전달을 표시한다.
- [Gardères et al. (2024), Nature Communications 15, 4782](https://doi.org/10.1038/s41467-024-49129-9)의 Figure 6F 원그림, 캡션과 감각·선택 표현을 정의한 본문을 대조했다. mean 이동을 화살표로, 설정 내 공동 변동을 타원으로 구별하는 표현을 참고했다. 원그림의 타원은 관측 trial에 맞춘 것이며 b의 타원은 가상 covariance 구조를 표시한다.

## Caption

**Figure 1. Pharmacological pathways, mean shifts, and covariance.** **a,** Fixed herb doses feed into multiple compounds and targets, whose effects converge on the final response. Dashed arrows indicate examples of factors that may vary at each stage. The two labeled pathways illustrate routes through which target activity can affect the response. **b,** The horizontal and vertical axes show illustrative effects of pathways 1 and 2 on a common schematic scale. Circles and squares mark the means of two hypothetical conditions, and black arrows show their displacement from condition 1 to condition 2. Ellipses represent the covariance structure within each condition. Rows show whether the two pathway means shift in the same or in opposite directions. Columns show negative, zero, and positive within-condition covariance. The same mean shift is used across each row. The conditions illustrate possible relationships and do not specify an intervention or an add-on comparison. The figure does not assign weights to the pathways or determine the variance of the final response.

## 검수 기록

- Gate 0–1. 플랜과 정의를 먼저 기록했다. 여섯 칸의 공통 좌표, mean 점과 화살표의 시작·끝, 각 열의 covariance 부호, 동일한 주변 variance를 모두 대조했다. 그림에 사용한 값은 가상 배치에만 쓰이며 생물학적 관측값은 없다.
- Gate 2–3. PDF 120 dpi 렌더와 300 dpi PNG를 확인했다. 왼쪽 행 제목을 줄이고 행 사이 간격과 하단 범례 여백을 다시 확인했다. 밝기 235 미만 기준 바깥 여백은 좌·우·상·하 약 5.9·10.4·6.1·2.1 mm다. Colorspacious Machado 모델로 흑백과 protanomaly·deuteranomaly 강도 100을 대조했다. 모양과 선종류로 두 설정을 구분할 수 있다. 180 × 175 mm 벡터 PDF, 글자 8–12 pt, 선 0.8–1.2 pt, Arial 포함. PDF 자동 검사 위반 0건이다. SVG의 글자는 편집 가능하며 그림 안의 문구는 모두 영어다.
- Gate 4. 교수님 발표 원그림과 각 패널을 비슷한 표시 크기로 대조했다. 첫 독립 판독 후 두 경로의 라벨과 mean 점 설명을 추가했다. 재판독 후 화살표로 설정 1에서 설정 2로의 방향을 표시하고, 경로 라벨과 하단 설명의 간격을 조정했다. 설정을 구체적인 실험군으로 해석하거나 최종 variance를 타원만으로 판정하지 않도록 캡션에 비교 범위를 명시했다. 실제 사람 독자 시험과 저널 제출 규격 확인은 남아 있다.
- PDF SHA-256 `85d60050fcd04f359af818a527e1337a11ce89e71247f420adade86bdb6f80c1`.
