> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Figure 8 전혈 점도와 RCEI: 설계·검수

## Gate 0 — 제작 전 설계

질문: 전혈 점도의 평균과 동물 간 variance에 따라 선택되는 배합들이 다른 혈액 반응인 RCEI에서는 어떤 평균과 variance를 보이는가? 관측 결과: 전혈 점도의 평균·variance 평가에 따라 S2·S5·S3가 선택되고 RCEI에서는 S3 평균이 모델군에 가깝지만 S5는 정상군 방향에 더 가깝다. 독자가 먼저 볼 관계: 선택된 세 배합 중 S3는 RCEI variance가 가장 작지만 평균이 모델군에 가깝고 S5는 평균이 높다.

기존 도판과 생성 코드를 보존하고 복사한 코드를 수정한다. a는 기존 아홉 배합의 전혈 점도 평균(x)과 동물 간 variance(y); b는 연구자가 바꾸는 연속 가중치 λ(x)별 선택 배합; c는 이산적 세 가중치(x)·배합(y)의 기존 모의 선택 빈도; d는 기존 전혈 점도 선택 결과에 등장한 S2·S5·S3의 RCEI 평균(x)·동물 간 variance(y). 점 하나는 군별 쥐 10마리의 요약이고 두 지표는 동일 군이다. 배합 간 개별동물 대응선을 그리지 않는다. RCEI 표의 정상·모델군 평균은 d의 세로 참고선이며 개체별 값이나 동등성 경계가 아니다. a의 독립된 평균·variance의 개별 95% 구간은 종전대로 S2·S3에만 표시한다. d는 관측 요약값을 표시하고 기존 조건부 비교구간은 본문에 보존한다.

색·모양: 기존 프로젝트 토큰 C_BLUE S2 원, C_GREY S5 원, C_VERM S3 사각형을 a·b·d에 통일하고 직접 라벨한다. c의 파랑 색상은 배합이 아닌 선택 빈도이므로 별도 색상 막대에 명기한다. 전혈 점도 평균은 낮은 방향, RCEI 평균은 높은 방향이므로 축에 그 방향을 명시한다. b는 전혈 점도의 선택 결과이며 두 지표를 합친 선택이 아니다. d의 세 배합은 b 결과를 본 뒤 선택했다. 183×190 mm를 초기 최종 크기로 설정하고 10 pt 축, 9 pt 눈금, 12 pt 패널 문자, 1.2 pt 축으로 전체 역할을 통일한다. 저널 미정. 190 mm 높이는 네 패널·축 정의를 실제 크기로 읽기 위한 작업용 크기이며 최종 게재 규격은 미정이다. PDF·SVG·300dpi PNG로 출력한다.

대안: 두 지표를 3개 배합별 수치만 나열한 막대로 그리면 평균과 variance의 교환 관계가 분리된다. 평균–variance 좌표는 각 배합에서 두 값을 동시에 읽고 a의 전혈 점도와 d의 RCEI에서 배합의 위치가 달라지는지를 비교한다. 9개 RCEI 배합을 모두 추가하는 것은 전혈 점도에서 선택된 세 배합의 해석 질문과 달라 보충 자료에 둔다.

참고: Furutachi et al. 2024 Nature Figure 2c 원그림을 스킬 출처 보고서의 실제 삽입 이미지에서 확인했다(`verification/reference_furutachi2024_fig2.png`). 두 연속 변수의 좌표와 0 기준선을 이용한 산점도라는 표현을 참고한다. 원문 Figure 2 caption·Methods는 시각 피질 뉴런의 칼슘 이미징과 기대·예상외 자극에 따른 세포별 반응 차이를 설명한다(https://www.nature.com/articles/s41586-024-07851-w). 해당 원그림은 개별 세포의 두 반응이고 본 도판은 동물군 요약 평균·variance이므로 표본 단위·상관계수·P값·점의 수를 옮기지 않는다. 기존 a의 Kitano 2010 Figure 1A는 평균과 SD에 따른 가상의 선택 공간으로 두 좌표로 배합별 평균·variance를 나타내는 구성만 참고한다(https://link.springer.com/article/10.1038/msb.2010.40). 원 논문은 개념 도식이므로 실측 후보의 곡선이나 선형 연결은 가져오지 않는다. b·c의 참고와 이전 검수는 원본 `code/scripts/261029_cxc_figure8/README.md`에 보존한다.

입력: `results/final/261025_cxc_mean_variance/moments.csv`, `selection_intervals.csv`, `selection_uncertainty.csv`, 원문 보충 Table S1과 기존 원표 대조. 출력: `results/final/261029_cxc_figure8_rcei/figure8.{pdf,svg,png}`. 기존 통계 결과만 사용한다.

## Gate 1–4 — 자료 대조·검수 및 수정

- **Gate 1:** 원문 보충 Table S1 DOCX의 S1–S9 전혈 점도(150/s)·RCEI 평균과 SD 18쌍, 정상·모델 평균 4개를 기존 `moments.csv`와 대조했다. 모두 일치하며 각 군 n=10이다. 표시한 variance는 기존 CSV의 SD 제곱이다. a는 9개 배합, d는 b에서 선택한 3개 배합이며 선택은 사후다. b·c는 기존 결과 전체 행을 그대로 읽는다. 본문과 보충표는 같은 동물군의 요약이며 새 계산을 하지 않았다.
- **Gate 2:** 183×190 mm PDF의 150 dpi 렌더와 300 dpi PNG를 눈으로 확인했다. a의 S1·S4 라벨이 가까워 S1을 왼쪽, S4를 아래로 옮겼고 재렌더에서 구분된다. d의 기준선이 S3 점을 가리지 않도록 자료 뒤에 배치했고 모델·정상 선에 `mean`을 추가했다. 각 패널 축 내 범위는 a의 S2 분산 신뢰구간 전체와 d의 세 점·정상/모델 평균을 담는다. a의 점들이 아래쪽에 모이는 것은 S2의 긴 구간을 동일 축에서 보존한 결과다. d의 RCEI 평균 범위는 기준선과 세 배합을 보이고 variance의 0을 포함한다. 패널 사이와 하단 문구·축 글씨의 잘림을 재확인했다. 같은 역할의 축 10 pt, 눈금·직접 라벨 9 pt, 패널 문자 12 pt, 축선 1.2 pt다.
- **색각·흑백:** 최종 PDF 렌더에 colorspacious 1.1.2의 Machado protanomaly·deuteranomaly severity 100 및 PIL 흑백을 적용했다. 세 배합은 이름으로, S3는 사각형으로도 구분된다. c의 파란색은 범례가 설명하는 선택 빈도다. 모사 PNG를 직접 확인했다.
- **Gate 3:** `verification/preflight.json`에서 목표 183×190 mm, 실제 182.88×189.992 mm, 글씨 7–12 pt, 선 0.8–1.2 pt, 글꼴 내장과 텍스트 추출, 열지도 약 300 dpi, issue 0을 확인했다. SVG와 PNG를 별도 제공한다. 저널 규격과 실물 출력은 미정·미실시다.
- **Gate 4:** Furutachi Figure 2c와 같은 크기 수준에서 산점도 패널을 대조했다. 원그림의 점은 개별 뉴런이고 d의 점은 군 요약으로, 원그림의 상관·p값을 사용하지 않는다. d에서 S3가 모델 평균 근처에 있고 S5가 정상 평균 방향으로 더 높으며 세 배합의 variance도 구분된다. a와 d는 평균의 유리한 방향을 각각 축에 적었다. 실제 사람을 대상으로 한 독자 시험은 미실시다.
- **독립 무정보 검토:** 초기 도판만 제공한 별도 에이전트가 a의 S1·S4 접촉, S6·S8 구분, S2·S3만의 구간, a의 큰 variance 범위; b의 축 생략·극한·경계 동률; c의 이산 λ, 반올림과 색의 의미; d의 모델·정상선의 의미, 구간 부재 및 S3와 모델의 근접; 패널 순서, S5의 회색, 평균 방향 차이와 RCEI 약어를 지적했다. Furutachi Fig. 2c의 0 기준선·좌표를 참고하되 d의 세로선은 정상·모델의 **평균만** 표시한다는 직접 라벨과 하단 설명으로 바꾸고, 점이 선 위에 오도록 수정했다. S1·S4 라벨은 재배치했다. 원본 도판에서 사용한 Getaneh Figure 2와 Boyarchenko Figure 3a–b를 대조해 b의 경계·축 생략·∞의 뜻을 하단에 명시했다. Wiesenfarth Figure 3·5와 대조해 c는 선택한 세 값의 이산 열이며 빈도 색상임을 축·하단에 명시하고 0.0의 반올림을 적었다. a의 구간은 연구상 핵심 비교 S2·S3만 보여주고 d의 점에는 구간이 없음을 명시하며 RCEI의 S3/S5 기존 비교구간은 결과 문단에 보존했다. 아홉 배합의 전체 그림·세 선택 배합의 보조 지표를 구별하기 위해 d는 세 점을 유지하고 S5의 이름을 직접 표시했다. a–b–c–d는 지그재그지만 a와 d를 세로로 배치해 평균·variance의 두 좌표를 비교할 수 있게 했다. RCEI 풀네임과 지표별 유리한 방향을 그림에 기재했다. 수정 후 최종 PDF·색각 모사와 수치를 다시 확인했다.

## 파일 SHA-256

- `results/final/261025_cxc_mean_variance/moments.csv`: `00a07e9045b1f1258ff07f20687b5df134e823d3718643b8d4042a17895f6b30`
- `results/final/261025_cxc_mean_variance/selection_intervals.csv`: `74bf89f1c3e133a508f08faf77db3ed28c4af0c665768c7bed9d95e71c35326e`
- `results/final/261025_cxc_mean_variance/selection_uncertainty.csv`: `72f76d39f16a1bf898ecf1881da03e201c35091a352a2b22fe0b90e8de7a5492`
- `results/final/261029_cxc_figure8_rcei/figure8.pdf`: `9c8b265019b7dfe106a882a9728fbb57aa4aff77a177d9145dfd097b7edec690`

## 2026-10-29 하단 여백과 정렬 재검수

사용자가 c 아래 여백과 d·c 하단의 어긋남을 지적해 a·d의 높이를 각각 58.9→56.1 mm, 55.1→52.3 mm로 조정하고 c를 아래로 확장했다. d·c 데이터 영역의 하단은 모두 canvas 아래쪽에서 38.0 mm다. c의 높이는 68.4→85.5 mm다. 좌표 범위·값·불확실성·색·글자 크기는 바꾸지 않았다. 이 수정 전 이미지는 `verification/figure8_before_spacing.png`에 보존했다.

최종 PDF 150 dpi 렌더를 직접 확인했다. c 열지도와 d 산점도의 바닥선이 맞고 c 축 라벨과 하단 설명이 겹치지 않는다. a의 S2 variance 구간 전체, d의 세 배합과 정상·모델 평균선이 보인다. a의 아래쪽 자료 밀집은 긴 S2 구간을 표시한 결과이며 축 범위를 임의로 자르지 않았다. 패널 안·사이·캡션 여백과 전체 글씨 크기를 다시 확인했다. PDF preflight는 182.88×189.992 mm, 글씨 7–12 pt, 선 0.8–1.2 pt, 글꼴 내장, issue 0이며 `verification/preflight.json`에 저장했다. 흑백과 Machado protanomaly·deuteranomaly severity 100 모사를 최종 파일에서 다시 만들었다. 배치만 변경했으므로 이전의 도판 무정보 검토를 참조하고 새 독립 독자 시험이나 실물 인쇄는 하지 않았다. 목표 저널의 최종 규격은 미정이다.
