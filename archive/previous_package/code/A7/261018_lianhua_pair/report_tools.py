"""Small HTML helpers; scientific calculations remain in analysis modules."""
import base64
from html import escape
import os
from urllib.parse import quote
import numpy as np


def number(value, digits=2):
    if isinstance(value,(float,np.floating)) and not np.isfinite(value):
        return '해당 없음'
    if isinstance(value,(int,float,np.integer,np.floating)):
        return f'{value:,.{digits}f}'.rstrip('0').rstrip('.') if digits else f'{value:,.0f}'
    return str(value)


def table(frame, columns, caption, identifier):
    head=''.join('<th>'+escape(label)+'</th>' for key,label in columns)
    rows=[]
    for r in frame.to_dict('records'):
        rows.append('<tr>'+''.join('<td>'+escape(number(r[key]))+'</td>' for key,label in columns)+'</tr>')
    return f'<div class="table-scroll" id="{identifier}"><table><caption>{caption}</caption><thead><tr>{head}</tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'


def figure(output, stem, identifier, caption):
    content=base64.b64encode((output/'figures'/f'{stem}.png').read_bytes()).decode()
    return f'<figure id="{identifier}"><img src="data:image/png;base64,{content}" alt="{escape(caption)}"><figcaption>{caption}</figcaption></figure>'


def equation(body, identifier, tag):
    return f'<div class="equation" id="{identifier}"><math display="block" xmlns="http://www.w3.org/1998/Math/MathML"><mrow>{body}</mrow></math><span>({tag})</span></div>'


def local_link(path, target, text):
    return '<a href="'+quote(os.path.relpath(path,target.parent))+'">'+escape(text)+'</a>'


def inline_math(body):
    return '<math xmlns="http://www.w3.org/1998/Math/MathML"><mrow>'+body+'</mrow></math>'


STYLE='''
:root{color-scheme:light;--nav-width:260px;--ink:#192a34;--ground:#f3f2ef;--line:#cad1d5;--accent:#225e78}
*{box-sizing:border-box}html{scroll-padding-top:24px}body{margin:0;background:var(--ground);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;line-height:1.92;font-size:17px;word-break:keep-all;overflow-wrap:anywhere}
main{min-width:0;max-width:1110px;margin:0 32px 0 calc(var(--nav-width) + 32px);padding:60px clamp(28px,4vw,64px) 90px;background:white;min-height:100vh}
.report-sidebar{position:fixed;inset:0 auto 0 0;width:var(--nav-width);height:100vh;height:100dvh;padding:30px 22px 24px 26px;display:flex;flex-direction:column;border-right:1px solid var(--line);background:var(--ground);font-size:12px;line-height:1.55;z-index:2}
.nav-brand{flex:none;margin-bottom:16px;padding-bottom:20px;border-bottom:2px solid var(--ink)}.nav-title{display:block;color:var(--ink);font-size:15px;font-weight:700;text-decoration:none;line-height:1.65}
#report-toc{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;padding-right:6px}
#report-toc ul{list-style:none;margin:0;padding:0}#report-toc li{margin:0}#report-toc ul ul{margin:2px 0 7px;padding-left:14px}
#report-toc a{display:block;padding:5px 0;color:#455660;line-height:1.55;text-decoration:none}#report-toc ul ul a{padding:4px 0}
#report-toc a:hover,#report-toc a[aria-current]{color:var(--accent);text-decoration:underline;text-underline-offset:3px}#report-toc a[aria-current]{font-weight:700}
.toc-group+.toc-group{margin-top:18px}.toc-group-title{margin:0 0 6px;color:#62717b;font-size:11px;font-weight:600}
.document-tools{flex:none;margin-top:18px}.document-tools button{width:100%}.nav-toggle{display:none}
button{font:inherit;border:1px solid #aab8bf;background:transparent;color:var(--ink);padding:9px 12px;cursor:pointer;text-align:left}button:hover{background:#e7ecee}
header{padding-bottom:28px;margin-bottom:24px;border-bottom:2px solid var(--ink)}h1{font-family:"AppleMyungjo","Batang",serif;font-size:clamp(30px,3.2vw,42px);line-height:1.45;letter-spacing:-.045em;font-weight:600;margin:0 0 24px}
h2{font-size:25px;line-height:1.5;margin:54px 0 26px;padding-top:22px;border-top:1px solid var(--line)}h3{font-size:18px;line-height:1.65;margin:34px 0 16px}p{margin:0 0 19px}
a{color:var(--accent);text-underline-offset:3px}mark{background:#fff0bc;color:inherit;padding:2px 0}.small{font-size:13px;color:#62717b}
figure{margin:32px 0;padding:18px 0;border-block:1px solid var(--line)}img{display:block;width:100%;height:auto}figcaption{font-size:13px;line-height:1.8;color:#43525c;margin-top:16px}
.table-scroll{overflow-x:auto;max-width:100%;margin:26px 0;overscroll-behavior-inline:contain}table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.75;min-width:600px}
th,td{padding:10px 12px;vertical-align:top;border-bottom:1px solid #d8e0e4;text-align:left;min-width:100px}th{background:#f0f4f5;font-weight:600}td:first-child,th:first-child{min-width:150px}#table7 td:last-child{overflow-wrap:anywhere}caption{text-align:left;font-weight:600;margin-bottom:12px;line-height:1.8}
.equation{display:flex;align-items:center;gap:20px;max-width:100%;padding:18px 16px;margin:24px 0;background:#f5f7f8;overflow-x:auto}.equation math{display:block;flex:1;min-width:0;width:auto;margin:0 auto;font-size:1.1em}.equation span{flex:none;color:#52616a}math{letter-spacing:0}
details{margin:20px 0;padding:14px 0;border-block:1px solid var(--line)}summary{cursor:pointer;font-weight:600;line-height:1.75}details[open]>summary{margin-bottom:16px}
code,pre{font-size:12px;overflow-wrap:anywhere}pre{white-space:pre-wrap;background:#f5f7f8;padding:16px}section,h2,h3,figure,.table-scroll,.equation,details{scroll-margin-top:24px}li{margin:.5em 0}
.skip-link{position:fixed;top:-100px;left:20px;background:white;padding:10px;z-index:5}.skip-link:focus{top:12px}:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
@media(min-width:1600px){main{margin-left:calc(var(--nav-width) + (100vw - var(--nav-width) - 1174px)/2)}}
@media(max-width:1050px){:root{--nav-width:220px}.report-sidebar{padding:24px 16px}main{margin-right:20px;margin-left:calc(var(--nav-width) + 20px);padding:40px 28px}}
@media(max-width:800px){html{scroll-padding-top:110px}body{font-size:16px}.report-sidebar{position:sticky;inset:auto;top:0;width:auto;height:auto;padding:12px 18px;border-right:0;border-bottom:1px solid var(--line)}.nav-brand{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:0;padding:0;border:0}.nav-title{font-size:13px;max-width:75%}.nav-toggle{display:block;flex:none}.report-sidebar nav{display:none}.report-sidebar.toc-open nav{display:block;max-height:45vh;margin-top:12px}.document-tools{display:none}main{margin:0;max-width:none;min-height:0;padding:30px 20px 60px}h1{font-size:30px}h2{font-size:23px}section,h2,h3,figure,.table-scroll,.equation,details{scroll-margin-top:110px}.equation{padding:14px 8px}}
@media print{body{background:white;font-size:10pt;line-height:1.75}.report-sidebar,.skip-link{display:none}main{margin:0;max-width:none;min-height:0;padding:0}h1{font-size:25pt}h2{font-size:17pt}h3{font-size:12pt}h2,h3{break-after:avoid}figure{break-inside:avoid}figure img{max-height:230mm;object-fit:contain}.table-scroll{overflow:visible}table{min-width:0;font-size:8pt}details{display:block}a{color:inherit}.equation{overflow:visible}p{orphans:3;widows:3}}
'''
