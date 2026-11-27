# 다층 가상 최소 모형

교수 발표의 제조 상쇄와 공유 흡수 변동을 연결한 독립 가상 모형. 관측값을 입력하지 않는다. `model.py`는 정확한 선형 모멘트와 유계 균등분포 적분, `run_analysis.py`는 전체 격자·검산을 산출하고 `plot_figures.py`는 결과를 그린다. 기존 시령탕 toy는 함수 구조가 달라 새 구현하되 공통 스타일 모듈은 재사용한다.

재현: 프로젝트 루트에서 `python3 code/scripts/261029_multilayer_minimal/run_analysis.py` 후 `python3 code/scripts/261029_multilayer_minimal/verify.py`, `python3 code/scripts/261029_multilayer_minimal/plot_figures.py`, `python3 code/scripts/261029_multilayer_minimal/build_report.py`를 차례로 실행한다. NumPy·Matplotlib·markdown-it-py·BeautifulSoup 필요. 출력 `results/final/261029_multilayer_minimal/`. 각 매개변수·가정·해석은 `report.html` 참조.
