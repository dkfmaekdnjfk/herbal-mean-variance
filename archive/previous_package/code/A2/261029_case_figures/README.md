> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 가상 사례의 잠정 논문 Figure 6·7

기존 세 본초 모형과 기존 추출 격자를 그대로 읽어 관계 비교와 조건·선택을 분리한다. 교수 발표와 문헌의 관측/가정 구분, 패널별 설명과 링크는 `results/final/261029_case_figures/report.md` 참조. 관측 실험을 추가하지 않는다.

재현: 프로젝트 루트에서 `python3 code/scripts/261029_case_figures/plot_figures.py` 및 `python3 code/scripts/261029_case_figures/verify.py`. NumPy·Matplotlib 필요. 출력은 `results/final/261029_case_figures/figure{6,7}.{png,pdf,svg}`. 기존 모델과 CSV는 수정하지 않는다. `plot_figures.py`는 기존 추출 도판의 함수 활용과 스타일을 참고하되 두 그림의 비교와 패널 구성이 달라 새로 작성했다. 기존 추출 격자의 계산 검증은 `python3 code/scripts/261029_extraction_case/verify.py`.

advisor 검토 반영: Figure 7c는 기존 입력 분산의 정확한 경계와 비선형 출력 경계를 비교하고 음수 B 입력 가능 영역을 구분한다. Figure 7d는 고정 g=0.8에서 q와 λ에 따른 후보 선택을 나타낸다. Figure 6은 H 입력 관계의 유지·변화를 표시한다. 이전 도판과 보고서는 결과 폴더 `pre_advisor/`에 보존한다. 보고서 HTML 생성은 `python3 code/scripts/261029_case_figures/build_report.py`이며 markdown-it-py를 사용한다. 재현 시 출력만 덮어쓴다.
