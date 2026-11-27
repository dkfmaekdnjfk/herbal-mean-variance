> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# 세 가지 가상 본초 추가 모형

고정된 기존 본초/처방 H에 가상 본초 B를 더하는 추출 온도·국소 pH·기존 성분의 X 민감도 조절을 계산한다. 모든 계수와 X의 분포는 설명을 위한 가정이며 특정 본초에 적합한 값이 아니다. Gillard 약물 수치와 Li/Liu 수치를 본초 parameter로 사용하지 않는다.

실행: 프로젝트 루트에서 `python3 code/scripts/261028_three_herbal_models/run_analysis.py`와 `python3 code/scripts/261028_three_herbal_models/verify.py`. NumPy·Matplotlib 필요. HTML 보고서 재생성은 `python3 code/scripts/261028_three_herbal_models/build_report.py`이며 markdown-it-py가 필요하다. 산출물은 `results/final/261028_three_herbal_models/`. 코드 본체는 새로운 세 상황의 가상 모형이므로 기존 약물-수용체 계산을 복사하지 않았다. 그림은 `code/scripts/_figstyle.py`를 사용한다. `report.md`는 해설 원문이다.

조건 변수 X와 독립 추가 잡음은 각각 균등분포[-1,1]이다. `dose_grid.csv`는 사례 3종 × 추가량 201개, `sensitivity.csv`는 사례 3종 × 기전 강도 5 × 잡음 4 × 포화 상수 4 = 240개, `choice_grid.csv`는 사례 3종 × λ 401개다. 48점 Gauss–Legendre 적분으로 평균·variance 계산; `verify.py`는 96점과 대조한다. 대조와 분해의 목적·한계, 출처 및 해석은 보고서 참조.

## 보완 효과와 새 변동의 조건별 영역

`python3 code/scripts/261028_three_herbal_models/boundary_analysis.py`는 기존 `model.py`의 함수와 parameter를 재사용해 b=1, K=1에서 보완 강도 배수 0–2(101개)와 독립 입력 변동 진폭 q=0–0.6(121개)의 사례별 격자, Figure 3 및 선택 경계를 계산한다. qη의 SD는 q/√3. `python3 code/scripts/261028_three_herbal_models/verify_boundaries.py`로 행 수, 96점 적분, 선형 대조의 닫힌식과 대표 후보 선택·경계를 검산한다. 선형 대조와 비선형 출력을 구분하며 범위 전체의 생물학적 가능성·성공 확률로 해석하지 않는다. 그림 점선 위에서는 B의 조건별 기능 입력이 음수가 될 수 있다.

## 기존 결과의 그림만 다시 그리기

`python3 code/scripts/261028_three_herbal_models/render_existing.py`는 저장된 `dose_grid.csv`, `choice_grid.csv`, `compensation_noise_grid.csv`를 읽어 Figure 1–3만 갱신하며 모형 값과 CSV를 다시 계산하지 않는다. 세 그림은 `code/scripts/_figstyle.py`의 팔레트·패널 문자·푸터를 사용한다. PDF 캔버스 크기는 각각 165×175 mm, 165×65 mm, 165×125 mm이다. 축 이름과 제목은 10 pt, 눈금·범례는 9 pt, 푸터는 8.5 pt, 패널 문자는 12 pt다. Figure 1·2의 주요 곡선은 2.4 pt, 기준선은 1.1–1.2 pt이며 Figure 3의 경계선은 1.6 pt다. 흑백 구분을 위해 Figure 3의 색 영역에 무늬를 더한다. 색은 각 행의 비교 대상별로 정의하며 범례를 가까운 공통 위치에 둔다. 지정 폭을 보존하기 위해 이 모듈에서만 `savefig.bbox=None`을 사용한다.
