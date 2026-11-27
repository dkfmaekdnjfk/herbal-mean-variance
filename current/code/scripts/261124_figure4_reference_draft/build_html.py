"""Self-contained Korean review document: actual reference images beside native draft panels."""
import base64
import csv
from html import escape
import json
from pathlib import Path
from data import OUT
from reference_content import REFERENCES
from reference_assets import prepare


def uri(path):
    p=Path(path);mime='image/jpeg' if p.suffix.lower() in ('.jpg','.jpeg') else 'image/png'
    return f'data:{mime};base64,'+base64.b64encode(p.read_bytes()).decode()


def picture(path,alt,full=None):
    src=uri(path);zoom=uri(full or path)
    return f'<button class="image-button" data-full="{zoom}" aria-label="{escape(alt)} 확대"><img src="{src}" alt="{escape(alt)}" loading="lazy"></button>'


def panel(row):
    ref=OUT/'references'/row['file'];full=OUT/'references'/row['full']
    own=OUT/'panels'/f"{row['id']}.png"
    return f'''<section id="panel-{row['id']}">
    <div class="status">{escape(row['kind'])}</div>
    <h2><span class="letter">{row['id']}</span> {escape(row['title'])}</h2>
    <div class="pair">
      <figure><div class="label">REFERENCE · 실제 원그림</div>{picture(ref,row['source'],full)}
       <figcaption><a href="{row['url']}" target="_blank" rel="noopener">{escape(row['source'])}</a><br>클릭하면 원그림 전체를 확대한다.</figcaption></figure>
      <figure><div class="label">OUR DRAFT · Figure 4{row['id']}</div>{picture(own,'우리 시안 패널 '+row['id'])}
       <figcaption>기존 model 식·숫자표와 대조한 검토용 시안. 클릭하면 확대한다.</figcaption></figure>
    </div>
    <div class="copy-grid"><div><h3>원그림이 보여주는 내용</h3><p>{escape(row['original'])}</p></div>
      <div><h3>우리 논문에서 보여줄 내용</h3><p>{escape(row['ours'])}</p></div></div>
    <div class="logic"><strong>논리적으로 대응하는 관계</strong><p>{escape(row['logic'])}</p></div>
    <p><strong>각 연구의 대상·가정</strong>　{escape(row['difference'])}</p>
    <p><strong>시안에 반영한 표현</strong>　{escape(row['decision'])}</p>
    </section>'''


def main():
    prepare()
    css=Path(__file__).with_name('comparison.css').read_text()
    rows=list(csv.DictReader((OUT/'distribution_summary.csv').open()))
    table=''.join('<tr>'+''.join(f'<td>{escape(str(v))}</td>' for v in
                 [{'K3':'F','input':'G'}[r['response']],r['candidate'],r['alpha'],r['beta_max'],f"{float(r['mean']):.5f}",f"{float(r['var']):.6f}",f"{float(r['ratio']):.4f}"] )+'</tr>' for r in rows)
    navigation=''.join(f'<a href="#panel-{r["id"]}">{r["id"]}</a>' for r in REFERENCES)
    html=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>Figure 4 · reference와 시안 비교</title><style>{css}</style></head><body>
    <header><div class="eyebrow">FIGURE 4 · REFERENCE & DRAFT</div><h1>무엇을 참고했고,<br>같은 비교를 어떻게 보여주는가</h1>
    <p class="lead">각 패널의 비교 질문에 대응하는 원그림을 확인하고 Figure 4 시안을 구성했다. 아래에서 reference와 시안을 나란히 읽고, 수식·관측 단위·판정 방식 중 무엇이 대응하는지 확인할 수 있다.</p>
    <p class="meta">2026-11-24 · 별도 검토안 · 원고·Word·PDF 변경 없음 · 이미지가 내장된 HTML</p></header>
    <nav aria-label="패널 탐색"><a href="#overview">전체 시안</a><a href="#centered">Distribution</a>{navigation}<a href="#boxplots">Box plot</a><a href="#continuous">연속 조건</a><a href="#methods">계산·검증</a></nav>
    <main><section id="overview"><h2>Figure 4 시안</h2><p>d의 그래프 영역을 44→77 mm로 넓히고 α를 연속적으로 바꾼 mean–variance 궤적을 표시했다. e·f는 A 대비 variance 변화율을 막대 길이와 0선의 양쪽 위치로 표시한다. g는 A 대비 score gain이며 h는 같은 선택 규칙의 조건별 요약이다. 개체별 값의 box plot은 아래 별도 비교에 함께 제시한다.</p>
    <div class="toolbar"><a href="figure4_compact.png" target="_blank">높이를 줄인 시안 PNG</a><a href="figure4_compact.svg" target="_blank">높이를 줄인 시안 SVG</a><a href="figure4_revised.png" target="_blank">이전 시안 PNG</a><a href="figure4_revised.svg" target="_blank">이전 시안 SVG</a><a href="continuous_variance.png" target="_blank">전체 SD 곡선 열기</a></div>
    <img class="full" src="{uri(OUT/'figure4_revised.png')}" alt="Figure 4 전체 시안 a부터 h까지">
    <p class="note">이번에 새로 선정한 reference는 이번 시안의 설계 근거다. 이전 제작 때 참고한 것으로 소급하지 않는다. ‘논리적 대응’은 입력–출력, distribution 비교, mean–variance 좌표, 최고 score 선택의 대응을 뜻한다. 각 연구의 물질·기전·계수는 패널별로 설명한다.</p></section>
    <section id="centered"><h2>값들의 퍼짐을 같은 중심에서 직접 비교한다</h2><p>각 조건의 mean을 0에 맞춰 겹친 histogram이다. Mean의 이동은 d에서 확인하고, 여기서는 중심 주변에서 값들이 퍼진 폭과 꼬리를 비교한다. 모든 값에서 같은 상수를 빼므로 각 조건의 variance는 그대로 보존된다. 각 조건의 SD로 나누지 않았다.</p>
    <div class="pair wide-pair"><figure><div class="label">REFERENCE · Bosia et al. (2012), Figure 5A</div>{picture(OUT/'references/bosia2012_fig5a.png','Bosia2012 Figure5A',OUT/'references/bosia2012_fig5.jpg')}<figcaption><a href="https://link.springer.com/article/10.1186/1752-0509-6-131">Gene autoregulation via intronic microRNAs and its functions</a><br>BMC Systems Biology 6:131 · DOI 10.1186/1752-0509-6-131</figcaption></figure>
    <figure><div class="label">OUR DRAFT · F, α=0.25의 distribution</div>{picture(OUT/'centered_a.png','Mean을 0에 맞춘 F distribution',OUT/'centered_distribution.png')}<figcaption>A 단독: 검정 점선 · β=0: 회색 파선 · β=0.8: 파란 실선. 아래 선분은 같은 중심의 ±1 SD다.</figcaption></figure></div>
    <div class="copy-grid"><div><h3>원그림이 보여주는 내용</h3><p>같은 target mean에서 조절 회로별 단백질 값의 distribution을 겹쳐 비교한다. Histogram은 Gillespie simulation이며 곡선은 mean·variance로 정한 gamma distribution이다. 조절 회로에 따라 폭과 peak가 달라지는 모습을 제시한다.</p></div><div><h3>우리 논문에서 보여줄 내용</h3><p>같은 조건의 A 단독·A+B의 β 작용 전후에서 개체별 값이 얼마나 좁게 모이는지 비교한다. F·G별로 같은 bin 경계와 축 범위를 사용했다. α=0.25와 0.5를 모두 제시한다.</p></div></div>
    <div class="logic"><strong>논리적으로 대응하는 관계</strong><p>Mean 위치의 차이와 distribution 폭의 차이를 구별하고, 공통 가로축에서 조절 전후의 폭·peak·꼬리를 비교한다. 원문은 mean을 맞춘 회로 설정이며, 우리는 각 계산값에서 그 조건의 mean만 빼서 위치를 맞춘다. 시안 histogram은 저장된 QMC 값 전체에서 계산했다.</p></div>
    <p>Variance 비 0.8은 SD 비 √0.8≈0.894에 해당한다. 현재 α=0.25·B SD=0.28의 A 대비 F variance 비는 0.8896이며 SD 비는 약 0.9432다. β 작용 전 A+B와 비교하면 variance는 약 15.8%, SD는 약 8.2% 감소한다. 실제 폭 차이를 읽고, 정확한 variance 감소량은 e·f의 길이와 함께 대조한다.</p>
    <img class="full" src="{uri(OUT/'centered_distribution.png')}" alt="Alpha 0.25와 0.5에서 중심을 맞춘 F·G distribution 전체 비교">
    <div class="toolbar"><a href="centered_distribution.png" target="_blank">Distribution 비교 크게 열기</a><a href="centered_histograms.csv">Histogram 전체 숫자표</a><a href="verification/centering_checks.json">중심 이동과 variance 보존 검증</a></div></section>
    {''.join(panel(r) for r in REFERENCES)}
    <section id="boxplots"><h2>같은 조건의 개체별 값도 함께 확인한다</h2><p>e·f의 variance 변화량을 계산한 F·G 값의 distribution이다. 상자는 중앙 50% 범위인 IQR을, 마름모는 mean을 표시한다. Variance 감소의 크기는 위 e·f의 막대 길이로 읽고, 여기서는 값의 중심·중앙 범위·수염 밖 값을 확인한다.</p>
    <div class="pair"><figure><div class="label">REFERENCE · Krzywinski & Altman (2014), Figure 4c</div>{picture(OUT/'references/krzywinski_fig4c.png','Krzywinski2014 Figure4c',OUT/'references/krzywinski2014_fig4.jpg')}<figcaption><a href="https://www.nature.com/articles/nmeth.2813">Nature Methods 11:119–120</a></figcaption></figure>
    <figure><div class="label">OUR DRAFT · 동일 조건의 box plot</div>{picture(OUT/'boxplot_comparison.png','동일 조건의 F와 G box plot')}<figcaption>같은 model·B SD·α·β·QMC 점의 F·G 값을 사용했다.</figcaption></figure></div>
    <p><strong>논리적 대응:</strong> 범주별 연속값을 같은 축에 놓고 quartile·median·mean을 나란히 비교한다. 원그림과 같은 box plot 통계를 사용했다. 상자 높이는 IQR이며 variance는 모든 값의 mean 주변 편차에서 별도로 계산한다.</p></section>
    <section id="continuous"><h2>B 자체 변동에 따른 전체 성립 범위</h2><p>본문 e·f는 B SD=0.28에서 성공·실패 조건을 비교한다. 전체 SD 설정 57개에 따른 경계는 아래 곡선에 유지했다. Input 변동 크기와 output variance를 연결하는 비교에 맞춰 Hu·Rappel·Levine의 원그림을 대조했다.</p>
    <div class="pair wide-pair"><figure><div class="label">REFERENCE · Hu et al. (2014), Figure 3a/b</div>{picture(OUT/'references/hu2014_fig3.jpg','Hu2014 Figure3 입력 SD와 output variance')}<figcaption><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC4457451/">Physical Review E 90:032702</a></figcaption></figure>
    <figure><div class="label">OUR DRAFT · 전체 SD 곡선</div>{picture(OUT/'continuous_variance.png','전체 B SD에 따른 variance 비 곡선')}<figcaption>원래의 전체 설정·곡선과 단계별 A 기준을 유지했다.</figcaption></figure></div>
    <p><strong>논리적 대응:</strong> 가로축에서 input SD를 바꾸며 세로축의 output variance가 어떻게 달라지는지 비교한다. 원문은 biochemical sensor의 time-averaged output variance이며, 우리는 각 단계 A variance로 나눈 비다. 세로축 기준 1은 각 단계의 A 단독과 같다는 뜻이다.</p></section>
    <section id="methods" class="methods"><h2>계산과 비교 기준</h2>
    <p>d–h에서 A 단독 dose는 1이며, 추가 처방에서는 같은 A에 B dose=1을 더한다. β_max=0은 β의 편차 감소 작용 제거 대조이며 α 작용은 남아 있다. c는 α=0·B component amount=0.50인 설명용 단면이다. Dose 1에서 B component amount는 manufacturing 조건에 따라 달라지며 c에서는 그중 기준값 0.50에 고정했다. d–h는 manufacturing·absorption·target·function 변동을 포함한 기존 다층 model의 결과다.</p>
    <p>e·f와 box plot에는 같은 seed 261029·power 15의 quasi-Monte Carlo(QMC) 적분점 32,768개를 사용했다. 상자는 Q1–Q3의 interquartile range(IQR), 흰 선은 median, 마름모는 mean이며 수염은 1.5 IQR 범위 안의 가장 먼 값까지 표시한다. 수염 밖 값도 모두 그린다. 이 표시는 가정한 X에 따른 distribution이다.</p>
    <p>e·f는 100×[Var(A+B)/Var(A)−1]을 막대 길이와 방향에 대응시킨다. α=0.25·B SD=0.28에서 β 작용 후 변화율은 F −11.04%, G −4.36%다. α=0.5에서는 F +2.68%, G +22.33%다. 따라서 β 전후 variance 감소와 A 단독보다 작은 variance를 막대 끝의 이동과 0선의 양쪽 위치에서 각각 판단한다.</p>
    <p>d는 같은 A·B dose에서 absorption 증가 작용의 상한 α를 바꾼 궤적이다. B SD=0.05/0.28·β_max=0/0.8의 곡선 4개를 α=0–0.75의 계산 설정 151개로 구했다. 기존 α 표식 16개는 원래 숫자표와 대조했다. β 작용이 있는 계산점에서 공동 개선은 SD=0.05의 α=0.01–0.61, SD=0.28의 α=0.01–0.45에서 성립한다. 이 범위는 α 간격 0.005의 계산점 기준이다. <a href="alpha_continuum.csv">연속 α 전체 계산표</a></p>
    <p>g는 각 처방의 mean−λ×variance에서 같은 λ의 A score를 뺀 값이다. 처방별로 같은 값을 빼므로 기존 최고 score 처방과 λ≈38.782의 전환 경계는 유지된다. h는 조건 행 8개·기존 선택 구간 21개를 보존한다. g는 α=0.25·B SD=0.05·β_max=0.8이며 e·f의 B SD=0.28과 구별해 표시했다.</p>
    <details><summary>e·f의 정확한 mean·variance와 출처 행</summary><div style="overflow-x:auto"><table class="numbers"><thead><tr><th>단계</th><th>처방</th><th>α</th><th>β_max</th><th>mean</th><th>variance</th><th>variance / A</th></tr></thead><tbody>{table}</tbody></table></div><p><a href="distribution_summary.csv">원본 행 번호를 포함한 전체 CSV</a> · <a href="verification/checks.json">수치·출력 검증 결과</a></p></details>
    <p class="evidence">입력: 기존 moments.csv 전체 12,312행·beta_contrasts.csv 2,052행·choice_intervals.csv 8,771행. Box plot의 mean·variance를 기존 표와 대조했다. 기존 model·숫자표·원고·그림의 SHA-256을 보존했다. <a href="../../../code/scripts/261124_figure4_reference_draft/README.md">제작 코드·설계 기록</a> · <a href="verification.md">검수 기록</a></p></section></main>
    <footer>Reference 이미지는 비교·비평을 위해 출처와 함께 제시했다. a의 Zhao2026 원이미지는 전체를 수정 없이 수록했다. 다른 reference의 패널 발췌는 클릭하면 보존한 전체 이미지 또는 원문 페이지를 볼 수 있다. h는 저자 공식 튜토리얼의 figure다.</footer>
    <dialog id="zoom"><button id="close-zoom">닫기</button><img id="zoom-image" alt=""><p id="zoom-label"></p></dialog>
    <script>const d=document.getElementById('zoom');document.querySelectorAll('.image-button').forEach(b=>b.addEventListener('click',()=>{{document.getElementById('zoom-image').src=b.dataset.full;document.getElementById('zoom-image').alt=b.querySelector('img').alt;document.getElementById('zoom-label').textContent=b.querySelector('img').alt;d.showModal();}}));document.getElementById('close-zoom').addEventListener('click',()=>d.close());d.addEventListener('click',e=>{{if(e.target===d)d.close();}});</script></body></html>'''
    (OUT/'report.html').write_text(html)
    (OUT/'reference_logic.json').write_text(json.dumps(REFERENCES,ensure_ascii=False,indent=2))
    print(OUT/'report.html')


if __name__=='__main__':main()
