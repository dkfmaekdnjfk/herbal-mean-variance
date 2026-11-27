"""Render saved estimates without refitting or generating additional observations."""
from html import escape as h
from pathlib import Path
import os
import re
import numpy as np
import pandas as pd
from source import REPORT, DEFAULT_OUT, ORDER, TRANS

def link(path,label,fragment=''):
    return f'<a href="{h(os.path.relpath(path,REPORT.parent))}{fragment}">{h(label)}</a>'

def fmt(x,d=4):
    return '∞' if np.isinf(x) else f'{x:.{d}g}'

def unit(u):
    return {'mPa*s':'mPa·s','not stated':'원표에 단위 미기재','index':'지수','s':'s'}[u]

def table(headers,rows):
    return '<div class="table-wrap"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'

def formula(tex,body):
    return '<div class="equation"><math xmlns="http://www.w3.org/1998/Math/MathML" display="block"><semantics><mrow>'+body+'</mrow><annotation encoding="application/x-tex">'+h(tex)+'</annotation></semantics></math></div>'

def inline_math(doc):
    """Render recurring inline symbols; preserve existing MathML, code and attributes."""
    expressions={'λ':(r'\lambda','<mi>λ</mi>'),'SD²':(r'\mathrm{SD}^2','<msup><mi>SD</mi><mn>2</mn></msup>'),
                 'χ²':(r'\chi^2','<msup><mi>χ</mi><mn>2</mn></msup>'),
                 '√10':(r'\sqrt{10}','<msqrt><mn>10</mn></msqrt>'),
                 'ȳ':(r'\bar y','<mover><mi>y</mi><mo>¯</mo></mover>'),
                 'Û':(r'\widehat U','<mover><mi>U</mi><mo>^</mo></mover>')}
    parts=re.split(r'(<[^>]+>)',doc);depth=0
    for j,part in enumerate(parts):
        if part.startswith('<'):
            if re.match(r'<(?:math|pre|code|style)\b',part):depth+=1
            elif re.match(r'</(?:math|pre|code|style)>',part):depth-=1
        elif depth==0:
            def render(match):
                tex,body=expressions[match.group(0)]
                return '<math xmlns="http://www.w3.org/1998/Math/MathML"><semantics>'+body+'<annotation encoding="application/x-tex">'+h(tex)+'</annotation></semantics></math>'
            parts[j]=re.sub('|'.join(map(re.escape,expressions)),render,part)
    return ''.join(parts)

def picture(name,caption,alt):
    path=DEFAULT_OUT/'figures'/f'{name}.png'
    url=os.path.relpath(path,REPORT.parent)
    return f'<figure><img src="{h(url)}" alt="{h(alt)}"><figcaption>{caption} '+link(path.with_suffix('.pdf'),'PDF')+'</figcaption></figure>'

def all_tables():
    m=pd.read_csv(DEFAULT_OUT/'moments.csv');e=pd.read_csv(DEFAULT_OUT/'selection_intervals.csv')
    meta=pd.read_csv(DEFAULT_OUT/'endpoints.csv');freq=pd.read_csv(DEFAULT_OUT/'selection_uncertainty.csv')
    c=pd.read_csv(DEFAULT_OUT/'contrasts.csv');herbs=pd.read_csv(TRANS/'cxc_herb_design.csv')
    out={}
    out['endpoints']=table(['지표','측정한 대상·의미','단위','원논문의 개선 방향','정상군 / Model군 평균'],[
        [h(r.label),h(r.meaning),unit(r.unit),'증가' if r.direction>0 else '감소',f'{r.control_mean:g} / {r.model_mean:g}'] for r in meta.itertuples()])
    out['herbs']=table(['배합 번호','삼칠 (%)','황기 (%)','현삼 (%)','단삼 (%)'],[
        [r['sample']]+[str(r[col]).split('-')[1] for col in ['PN_g_percent','RA_g_percent','RC_g_percent_printed','SM_g_percent']] for _,r in herbs.iterrows()])
    rows=[]
    for metric in ORDER:
        row=[metric]
        for rule in ['directional','normal_closeness']:
            en=e.query('outcome==@metric and rule==@rule and not point_only')
            row.append('<br>'.join(f'{r.sample}: {fmt(r.lambda_low)} ≤ λ ≤ {fmt(r.lambda_high)}' for r in en.itertuples()))
        rows.append(row)
    out['choices']=table(['지표','원논문 개선 방향으로 평균 평가','정상군 평균에 가까울수록 유리하게 평가'],rows)
    detail=[]
    for metric in ORDER:
        g=m.query('outcome==@metric').sort_values('sample');u=unit(g.unit.iloc[0])
        rows=[[r.sample,f'{r.mean:.2f} ± {r.sd:.2f}',fmt(r.variance),f'{fmt(r.mean_low)}–{fmt(r.mean_high)}',f'{fmt(r.variance_low)}–{fmt(r.variance_high)}'] for r in g.itertuples()]
        detail.append(f'<details><summary>{metric} · 평균 {u}, variance ({u})² · 9개 배합</summary>'+table(['배합','mean ± SD','variance = SD²','평균의 개별 95% CI','variance의 개별 95% CI'],rows)+'</details>')
    out['moments']=''.join(detail)
    out['contrasts']=table(['지표','평균만의 선택 → 비교 배합','개선량 차이 (95% CI)','variance 비 (95% CI)'],[
        [r.outcome,f'{r.mean_winner} → {r.candidate}',f'{fmt(r.benefit_difference)} ({fmt(r.benefit_low)}, {fmt(r.benefit_high)})',f'{fmt(r.variance_ratio)} ({fmt(r.ratio_low)}, {fmt(r.ratio_high)})'] for r in c.itertuples()])
    uncertainty=[]
    for metric in ORDER:
        text=''
        for rule,label in [('directional','원논문 개선 방향'),('normal_closeness','정상군 평균과의 거리')]:
            f=freq.query('outcome==@metric and rule==@rule')
            p=f.pivot(index='sample',columns='lambda_value',values='selection_frequency')
            rows=[[i]+[f'{100*x:.1f}%' for x in r] for i,r in p.iterrows()]
            text+=f'<p>{label}으로 평균 평가</p>'+table(['배합']+[f'λ={fmt(x)}' for x in p.columns],rows)
        uncertainty.append(f'<details><summary>{metric} · 모든 배합의 모의 선택 빈도</summary>{text}</details>')
    out['uncertainty']=''.join(uncertainty)
    return out
