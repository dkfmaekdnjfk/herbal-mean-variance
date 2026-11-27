"""Render result tables directly from saved numerical outputs, never from the figures."""
from pathlib import Path
import ast,csv,hashlib
import numpy as np
from analyze import OUT,ROOT

NAME={'A':'기존 A','effect':'A + 효과 후보','regulator':'A + 조절 후보'}


def load(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))


def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+
                     ['| '+' | '.join(map(str,r))+' |' for r in rows])


def inserts():
    curves=load('q_curves.csv');controls=load('controls.csv');geo=load('geometry_moments.csv')
    def get(candidate,q,response='K3'):
        return next(r for r in curves if r['seed']=='261029' and r['candidate']==candidate and r['response']==response and abs(float(r['q'])-q)<1e-9)
    main=[]
    for candidate,q in [('A',.05),('effect',.05),('regulator',.05),('effect',.28),('regulator',.28)]:
        r=get(candidate,q);g=get(candidate,q,'input')
        main.append([NAME[candidate],'—' if candidate=='A' else f'{q:.2f}',
            f"{float(r['mean']):.6f}",f"{float(r['var']):.6f}",f"{np.sqrt(float(r['var'])):.6f}",
            f"{float(g['ratio']):.4f}",f"{float(r['ratio']):.4f}"])
    control=[]
    for alpha in [0,.25,.5,.75]:
        for q in [.05,.28]:
            def row(resp):return next(r for r in controls if r['candidate']=='regulator'
                and r['response']==resp and float(r['rho'])==1 and float(r['uptake_max'])==alpha and abs(float(r['q'])-q)<1e-9)
            r=row('K3');g=row('input')
            control.append([f'{alpha:g}',f'{q:.2f}',f"{float(r['delta_mean']):+.6f}",
                f"{float(g['ratio']):.4f}",f"{float(r['ratio']):.4f}",'유지' if int(r['mean_maintained']) else '감소',
                '유지' if int(r['mean_within_1pct']) else '1% 초과 감소'])
    counts=[]
    for r in load('grid_outcomes.csv'):
        counts.append([NAME[r['candidate']],r['response'],r['total'],r['joint_success'],r['variance_increase'],r['mean_loss']])
    geometry=[]
    for candidate,q in [('A',.05),('effect',.05),('regulator',.05),('effect',.28),('regulator',.28)]:
        r=next(r for r in geo if r['candidate']==candidate and abs(float(r['q'])-q)<1e-9)
        geometry.append([NAME[candidate],'—' if candidate=='A' else f'{q:.2f}',
             *[f"{float(r[k]):.6f}" for k in ['var_between','local_projection','var_within','var_total']],
             f"{float(r['acute_angle_degrees']):.1f}°"])
    absorption=[]
    for rho in [0,.7,1]:
        for q in [.05,.28]:
            r=next(r for r in controls if r['candidate']=='regulator' and r['response']=='K3'
                   and float(r['rho'])==rho and float(r['uptake_max'])==.5 and abs(float(r['q'])-q)<1e-9)
            absorption.append([rho,f'{q:.2f}',f"{float(r['delta_mean']):+.6f}",f"{float(r['ratio']):.4f}"])
    code=[]
    for name,wanted in [('model.py',['evaluate','downstream']),('analyze.py',['run','utility_intervals','summaries']),
                        ('geometry.py',['conditional','diagnose']),('verify.py',['run']),('plot.py',['main_figure','geometry_figure'])]:
        p=Path(__file__).parent/name;txt=p.read_text();nodes=ast.parse(txt).body
        loc=', '.join(f'{n.name}:{n.lineno}–{n.end_lineno}' for n in nodes if isinstance(n,ast.FunctionDef) and n.name in wanted)
        code.append([f'[{name}](../../../code/scripts/261029_multilayer_candidates/{name})',loc,hashlib.sha256(p.read_bytes()).hexdigest()[:16]])
    layers=load('layer_moments.csv');stage=[]
    for key,name in [('ca','기존 A의 제조 성분'),('ea','기존 A의 유효 노출'),('t1','병렬 표적 1'),
                     ('t2','병렬 표적 2'),('signal','기능 입력 G'),('f','기능 출력 F')]:
        row=[name]
        for candidate,q in [('effect',.05),('regulator',.05),('effect',.28),('regulator',.28)]:
            r=next(r for r in layers if r['candidate']==candidate and r['stage']==key and abs(float(r['q'])-q)<1e-9)
            row.append(f"{float(r['ratio']):.4f}")
        stage.append(row)
    return {'{{MAIN_TABLE}}':table(['처방','후보 q','평균 F','variance F','SD F','입력 variance 비','F variance 비'],main),
            '{{CONTROL_TABLE}}':table(['흡수 증가 α','후보 q','평균 F 차이','입력 variance 비','F variance 비','엄격 평균','1% 허용 평균'],control),
            '{{GRID_TABLE}}':table(['처방','반응','설정 수','평균 유지·variance 감소','variance 증가','평균 감소'],counts),
            '{{GEOMETRY_TABLE}}':table(['처방','q','노출 전달 variance','국소 근사','후단 variance','전체 variance','주축과 기울기 각도'],geometry),
            '{{ABSORPTION_TABLE}}':table(['공유 적재량 ρ','후보 q','평균 F 차이','F variance 비'],absorption),
            '{{STAGE_TABLE}}':table(['변수·단계','효과 q=.05','조절 q=.05','효과 q=.28','조절 q=.28'],stage),
            '{{CODE_TABLE}}':table(['실제 코드','함수와 검토 줄','SHA-256 앞 16자리'],code)}
