"""Render the local Markdown report with its existing offline presentation."""
from pathlib import Path
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[3]
folder = ROOT/'results/final/261029_case_figures'
html = folder/'report.html'
old = html.read_text()
start = old.index('<body>') + len('<body>')
end = old.rindex('</body>')
body = MarkdownIt('commonmark', {'html': True}).enable('table').render((folder/'report.md').read_text())
html.write_text(old[:start] + body + old[end:])
