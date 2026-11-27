> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Figure 3 본문·보충 재배치

`python3 code/scripts/261029_figure3_revised/plot.py`는 기존 수치와 대비를 읽어 `results/final/261029_figure3_revised/figure3` 및 `figure3_supplement`의 PDF·SVG·300 dpi PNG를 만든다. 새 통계 검정은 없다. 이전 도판은 `results/final/261029_figure3_h1_h2/`에 보존한다. 기존 코드를 토대로 수정했고 data.py와 `_figstyle.py`를 재사용한다. 본문 183×185 mm, 보충 183×190 mm, 저널 미정이다.

본문 a: Shi 전체 12조건과 선택 네 조건, b: Li 두 배경의 동일 교체와 조건부 보정 구간, c: Chen 같은 출발점 대비와 보정 없는 조건부 구간. 보충 a: Shi 선택 네 조건, b: Chen 네 군 평균±SD, c: Chen 16개 대비 family의 기존 Bonferroni 구간 중 표시한 여섯 대비. 보충과 본문은 관측을 공유한다. 모든 선은 처리 조건이나 구간을 나타내며 개체 대응선이 아니다. Methods·Results 및 보충 캡션은 `obsidian/01_Paper/`에 있다.

## 표현 근거와 검수 (261029)

- Shi·Li의 서로 다른 농도 또는 배경 관계는 Ogungbemi 외 2021, *Toxics*, DOI 10.3390/toxics9050104, Figure 6의 한 축 위 관측과 조건별 선을 참고했다. 원문 캡션·§2.5와 원그림을 확인했다. 원문은 개별 배아와 적합곡선이며 여기의 Shi 값은 반복·산포 미보고이므로 개별 관측이나 적합곡선을 이식하지 않았다. Chen 두 세포주·군별 결과는 Ding & Nguyen 2012, *J Cancer Sci Ther*, DOI 10.4172/1948-5956.1000170, Figure 3의 처리군·조건별 비교와 caption·cell viability Methods를 확인했다. 원문은 독립 실험의 SEM이므로 Chen의 반복 종류를 대체하지 않았다. 기존 자료에서 원그림과 이 도판의 패널별 상대 크기를 나란히 시각 확인했다. IF·인용 수는 확인하지 않았다.
- 자료: Shi 12조건·선택 네 값, Chen 양 세포주 8군 평균·SD와 선택 6개 대비의 개별 및 보정 구간, Li 네 군과 24개 대비 보정 결과를 입력에 대조했다. 계산을 새로 하지 않았다.
- PDF: `pdfinfo`, `pdffonts`, `pdftotext`와 150 dpi PDF 렌더를 직접 확인했다. 폰트는 포함됐고 본문·보충의 제목과 패널은 잘리지 않는다. 흑백과 Machado 2009 완전 protan/deutan 모사에서 두 선의 모양·선종류, Chen 기호가 구분된다. 출력 폭·높이는 각각 183×184.9 mm, 183×190 mm이다.
- 독립 에이전트의 이미지 전용 검토에서 선택점 설명, Li 교체 표기, 보충의 SD 주석이 불명확하다고 하여 각각 핵심 Ber 대비 추가, replacement 명기, 불필요한 지시선 제거 후 최종 이미지를 다시 검토했다. 남은 한계는 Shi 0·1 눈금의 근접, 두 범례의 약어와 Li Δ 방향·SD/CI 정의 및 Chen 조건부 가정이 캡션을 필요로 한다는 점이다. 원문 캡션·방법 확인 결과 참고 도판도 조건 정의와 추정 정의를 캡션에서 풀고 있으며 여기서도 결과·캡션에 구체적으로 기록했다. 서로 다른 Chen CI 폭은 개별 및 다중 보정 조건이 다르므로 각 축 범위를 표기하고 수치의 비교는 본문·캡션을 따른다.
- 자동 PDF preflight는 현재 두 Python 환경에서 PyMuPDF를 찾지 못해 실행하지 못했다. 선 굵기·글자 크기 전수 자동 검사는 미완료다. 별도의 실제 독자 시험과 저널 규격 확인도 하지 않았다. 따라서 검토용 도판 초안이다.

## 본문·보충 PDF와 원고 재검수 (261030)

- 위 PyMuPDF 부재는 261029 당시 기록이다. 별도의 임시 가상환경에 PyMuPDF 2.0을 준비해 `scientific-figure/scripts/preflight_pdf.py`를 기존 PDF 두 개에 실행했다. 기준은 본문 183×185 mm, 보충 183×190 mm, 글씨 7 pt 이상, 선 0.5 pt 이상, 텍스트 추출·글꼴 포함이다. 저널별 확정 규격이 아니라 검토용 기준이다.
- 기본 허용오차 0.1 mm에서는 두 PDF의 폭이 182.880 mm로 목표 183 mm보다 0.120 mm 작아 각각 폭 항목 1건이 검출됐다. 높이는 본문 184.912 mm, 보충 189.992 mm였다. 허용오차를 0.2 mm로 지정한 재검사에서는 각각 0건이었다. 폭이 정확히 183 mm라는 뜻이나 저널 규격 통과라는 뜻은 아니다. 검사 JSON 네 개는 [verification_261030](../../../results/final/261029_figure3_revised/verification_261030/)에 둔다.
- 텍스트 크기는 두 PDF 모두 약 8–10 pt, PDF가 보고한 선은 본문 0.8–1.6 pt, 보충 0.8–1.3 pt였으며 Arial·Arial Bold가 포함됐다. 페이지당 1쪽, raster 이미지는 검출되지 않았다. 자동 검사에서 의미상 겹침·실제 인쇄 판독을 보장하지 않는다.
- 두 PDF에서 150 dpi 렌더를 만들어 전체를 직접 확인했다. 축과 패널, 조건 표기, footer의 잘림은 보이지 않았다. 본문 a의 0·1 μM 눈금은 가까워 1을 아래로 분리한 기존 표현이다. 실제 인쇄, 목표 저널 규격 및 사람 독자 시험은 실시하지 않았다.
- `data.py`가 읽는 기존 입력과 `plot.py`의 패널을 원고·캡션과 대조했다. Shi의 12조건·선택 네 값과 변화, Li의 6–9번 네 군·교체 방향 및 24개 대비 구간, Chen 두 세포주의 네 군·여섯 대비와 개별/보정 구간이 일치했다. 본문 c는 개별 Welch 구간, 보충 c는 같은 대비의 Bonferroni 구간으로 서로 다른 독립 관측이 아니다. Shi의 값이 평균인지와 반복·산포는 미보고이고 24·48시간의 출처 차이가 있어 보충 캡션에도 명시했다. Li와 Chen의 독립성·반복 가정, Li n=3 민감도 및 But 시약 정체는 본문 캡션에 남겨 두었다. 새 계산·새 검정은 하지 않았다.
- 입력 및 출력 대응: 본문 PDF SHA-256 `89871d152ebaff9fd2561ac4cb6cfa2b515bfeb1b24c0c1373a476cb3c3e3f54`; 보충 PDF `a314e64c29afd2e5e9b8f8caa1e2473d8434d0c6e83a053ac71b4f204e0fe516`. 기존 PDF·그림 수치는 수정하지 않았다. 패널 의미의 독립 독자 시험과 저널별 최종 확인은 남았다.
