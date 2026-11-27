"""Render the Korean research report with local MathML and navigation."""
from pathlib import Path
from html import escape
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
from report_data import inserts
ROOT=Path(__file__).resolve().parents[3]; out=ROOT/'results/final/261029_multilayer_candidates'
source=(Path(__file__).parent/'report_source.md').read_text()
for placeholder,value in inserts().items():
 assert source.count(placeholder)==1,placeholder
 source=source.replace(placeholder,value,1)
(out/'report.md').write_text(source)
md=MarkdownIt('commonmark',{'html':True}).enable('table')
soup=BeautifulSoup(md.render((out/'report.md').read_text()),'html.parser')
nav=[]
for i,h in enumerate(soup.find_all(['h2','h3'])):
 h['id']=f'section-{i}';nav.append(f'<a class="{h.name}" href="#section-{i}">{escape(h.get_text())}</a>')
for table in soup.find_all('table'):
 wrapper=soup.new_tag('div',attrs={'class':'table-wrap'});table.wrap(wrapper)
html='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>본초 추가 후보의 다층 반응과 평균–variance 선택</title><style>
:root{--ink:#263b34;--line:#d9e3dd}*{box-sizing:border-box}body{margin:0;font:16px/1.75 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif;color:var(--ink);background:#f8faf8}.layout{max-width:1400px;margin:auto;display:grid;grid-template-columns:250px minmax(0,1fr);gap:35px;padding:28px}nav{position:sticky;top:24px;align-self:start;max-height:90vh;overflow:auto;border-right:1px solid var(--line);padding-right:15px}nav strong{display:block;margin-bottom:12px}nav a{display:block;color:#34584a;text-decoration:none;font-size:14px;margin:5px 0}nav a.h3{padding-left:15px;font-size:13px}main{background:white;max-width:960px;padding:35px 45px;border:1px solid var(--line)}h1{font-size:28px;line-height:1.3}h2{font-size:21px;margin-top:48px;border-bottom:1px solid var(--line);padding-bottom:8px}h3{font-size:17px;margin-top:25px}p,li{word-break:keep-all}a{color:#21664e}.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:#f1f6f2}img{max-width:100%;height:auto;display:block;margin:auto}math{display:block;font-size:1.05em;overflow-x:auto;white-space:nowrap;padding:9px 0}code{background:#f2f4f2;padding:2px 4px;overflow-wrap:anywhere}@media(max-width:760px){.layout{display:block;padding:12px}nav{position:relative;max-height:none;border:0}main{padding:18px}}@media print{nav{display:none}.layout{display:block;padding:0}main{border:0;padding:0}h2{break-after:avoid}img{max-height:22cm;object-fit:contain}}
</style></head><body><div class="layout"><nav aria-label="목차"><details id="report-toc" open><summary>목차</summary>'''+''.join(nav)+'''</details></nav><main>'''+str(soup)+'''</main></div><script>if(matchMedia("(max-width:760px)").matches)document.getElementById("report-toc").open=false;</script></body></html>'''
(out/'report.html').write_text(html)
