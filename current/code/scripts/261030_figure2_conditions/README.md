# Figure 2 — 본초 추가의 일반 성립 조건

교정 원고 `obsidian/01_Paper/Theory_MeanVariance.md`의 정확한 추가 전후 조건·보완/잔여 경계·고정 covariance의 민감도 투영을 한 도판으로 연결한다. 기존 Figure 1·6·7의 코드·숫자·이미지는 수정하지 않는다.

```sh
python3 code/scripts/261030_figure2_conditions/plot.py
python3 code/scripts/261030_figure2_conditions/verify.py
python3 code/scripts/261030_figure2_conditions/visual_check.py
```

Python 3, NumPy, Matplotlib, Pillow와 Poppler를 사용한다. `model.py`는 가상 모멘트와 contour를 계산하고, `plot.py`는 공유 `_figstyle.py`의 실제 함수·토큰을 import한다. `visual_check.py`의 PDF 렌더·색각 근사 로직은 기존 `261029_multilayer_candidates/visual_check.py`를 복사한 뒤 이 도판에 한정해 수정한다. 기존 분석의 핵심 로직을 재작성하지 않는다. 새 패널의 본체는 이전 도판과 달라 새로 작성한다.

출력은 `results/final/261030_figure2_conditions/`의 `figure2.pdf/.svg/.png`, 전체 계산표·설정·검증·검수 기록이다. 그림에 필요한 축·기호·재현 정보를 영어로, caption·해설을 한국어 문서에 기록한다. 최종 크기 183×145 mm는 초안용 설정이며 저널 규정이 아니다. 역할별 글씨·선은 프로젝트의 큰 글씨·굵은 선 프로필을 따른다. 패널 c의 타원은 covariance contour로 표본·CI·균등분포의 실제 지지집합이 아니다.

`define.md`는 변수·입출력 정의, `DESIGN.md`는 설계·참고 원그림·Gate 검수·독립 이미지 판독 기록이다. Figure 1은 직관, Figure 2는 일반 조건의 읽는 법, Figure 6은 관계 종류, Figure 7은 다층 전파·선택이라는 역할을 유지한다.
