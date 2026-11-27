"""Render report.md as local self-contained HTML (images remain local)."""
from pathlib import Path
from markdown_it import MarkdownIt
root=Path(__file__).resolve().parents[3]
out=root/'results/final/261028_three_herbal_models'
source=(out/'report.md').read_text()
body=MarkdownIt('commonmark').enable('table').render(source)
css='''body{font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif;max-width:1100px;margin:3rem auto;padding:0 1.5rem;line-height:1.8;color:#243343}h1,h2,h3{color:#103753;line-height:1.35}h2{margin-top:2.8rem;border-bottom:1px solid #ddd;padding-bottom:.4rem}blockquote{margin:1.5rem 0;padding:.3rem 1rem;background:#edf5f8;border-left:4px solid #34789c}table{border-collapse:collapse;width:100%;font-size:.93em}th,td{padding:.55rem;border-bottom:1px solid #ddd;vertical-align:top;text-align:left}th{background:#eff5f7}img{max-width:100%;height:auto}pre{background:#f2f5f7;padding:1rem;overflow:auto}a{color:#176386}'''
(out/'report.html').write_text('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>가상 본초 추가 수학 모형</title><style>'+css+'</style></head><body>'+body+'</body></html>')
print(out/'report.html')
