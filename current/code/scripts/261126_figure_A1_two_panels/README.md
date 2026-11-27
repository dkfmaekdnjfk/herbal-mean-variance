# Figure A1의 2패널 판 (2026-11-26)

정본 원고(`통합 원고 이론 통합안 261126 …`) 부록 A.4의 Figure A1에서 패널 2개를 제외한 그림을 생성한다. 근거는 `obsidian/06_Plans/PLAN 261126d 부록의 본문 중복 정리와 분량 축소.md` 5절이다.

- 제외한 패널: 4패널 판의 a(Var(Δ), 2Cov(f₀,Δ), V₁−V₀의 막대)와 d(중심화한 ±1 SD 구간). a의 값은 본문 Figure 2c에, d의 variance 비는 본문 Figure 2a와 부록 A.4 문단에 있다.
- 남긴 패널: 4패널 판의 b(경계 r=κ(2−κ))를 a로, c(covariance 등고선과 sensitivity vector)를 b로 표시한다.
- 패널을 그리는 함수(`success_boundary`, `geometry`)와 모델(`moments`, `read_original`)은 `code/scripts/261030_figure2_conditions/`에서 import하며 고치지 않았다. 이 폴더의 `plot.py`가 정하는 것은 패널 선택, 패널 문자, canvas 크기(183×86 mm), 하단 설명, 출력 경로다. `verify.py`의 출력 검사 항목은 `261030_figure2_conditions/verify.py`를 참조했다.
- 4패널 판의 출력(`results/final/261030_figure2_conditions/`, `obsidian/99_Assets/figures/manuscript_261110/figure_A1.png`)은 다시 쓰지 않는다.

```sh
python3 code/scripts/261126_figure_A1_two_panels/plot.py
python3 code/scripts/261126_figure_A1_two_panels/verify.py
```

출력은 `results/final/261126_figure_A1_two_panels/`의 `figure_A1.pdf/.svg/.png`, `settings.json`, `text_bounds.json`, `verification.json`이다. 원고가 읽는 사본은 `obsidian/99_Assets/figures/manuscript_261126/figure_A1.png`다.

검수 기록(2026-11-26): 표시한 점 3개의 κ·r·δ와 sensitivity vector 3개, covariance가 모델 값과 일치한다(`verify.py`). PDF 크기 183×86 mm, 폰트 포함, 글자 영역이 canvas 안에 있다. 글씨 크기(9·10·12 pt)와 선 굵기는 4패널 판과 같다. PNG를 직접 열어 겹침과 잘림이 없음을 확인했다. 색각 모사와 흑백 확인은 4패널 판(`results/final/261030_figure2_conditions/verification/`)에서 같은 패널에 수행한 기록을 따르며 다시 실행하지 않았다. PyMuPDF가 없어 `preflight_pdf.py`는 실행하지 않았다. 독립 독자 시험은 실시하지 않았다.
