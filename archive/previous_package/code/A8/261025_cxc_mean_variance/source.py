"""Read preserved summaries and verify every cell against the official tables."""
from pathlib import Path
import importlib.util
import hashlib
import numpy as np
import pandas as pd
from lxml import etree

ROOT = Path(__file__).resolve().parents[3]
TRANS = ROOT / 'results/final/261001c_herb_pair_analysis/transcribed'
SRC = ROOT / 'obsidian/99_Assets/research_deliveries/20261003_net_pharm/05_extracted/studies/Xueshuantong_2014_Volume_1_Source_and_Results/sources'
XML = SRC / 'PMC4232446.1.xml'
DOCX = SRC / 'pone.0112675.s001.docx'
DEFAULT_OUT = ROOT / 'results/final/261025_cxc_mean_variance'
REPORT = ROOT / 'obsidian/06_Plans/REPORT 261025 복방혈전통 배합의 평균 반응과 variance에 따른 선택.html'
SAMPLES = [f'S{i}' for i in range(1, 10)]
ORDER = ['WBV5','WBV30','WBV50','WBV150','WBV200','PT','APTT','PV120','MPAR','EAI','RCEI']
LABELS = ['전혈 점도 · 5 s⁻¹','전혈 점도 · 30 s⁻¹','전혈 점도 · 50 s⁻¹','전혈 점도 · 150 s⁻¹','전혈 점도 · 200 s⁻¹','Prothrombin time · PT','Activated partial thromboplastin time · APTT','혈장 점도 · 120 s⁻¹','최대 혈소판 응집률 · MPAR','적혈구 응집지수 · EAI','적혈구 전기영동지수 · RCEI']
MEANINGS = ['저전단률에서 혈액 흐름에 대한 저항; 적혈구 응집의 영향을 받음','해당 전단률에서 전혈의 흐름 저항','해당 전단률에서 전혈의 흐름 저항','고전단률에서 혈액 흐름 저항; 적혈구 변형능의 영향을 받음','고전단률에서 혈액 흐름 저항; 적혈구 변형능의 영향을 받음','외인성 응고 경로를 평가하는 응고 시간','내인성 응고 경로를 평가하는 응고 시간','혈장 단백질 종류·농도 등에 따른 혈장 흐름 저항','ADP로 유도한 최대 혈소판 응집 반응','적혈구 응집 정도를 나타내는 지수','적혈구 전기영동 관련 지수; 저자는 적혈구 응집 관련 지표로 설명']
UP = {'PT','APTT','RCEI'}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def old_parser():
    path = ROOT / 'code/scripts/261001c_herb_pair_analysis/data.py'
    spec = importlib.util.spec_from_file_location('preserved_cxc_parser', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def load():
    parser = old_parser()
    all_data = pd.read_csv(TRANS / 'cxc_outcomes_all.csv')
    herbs = pd.read_csv(TRANS / 'cxc_herb_design.csv')
    rows = parser.docx_rows(DOCX)
    assert len(rows) == 15 and len(all_data) == 143
    lookup = all_data.set_index(['sample','outcome'])
    for row in rows[2:]:
        for metric, cell in zip(ORDER, row[2:]):
            m, sd = parser.mean_sd(cell)
            val = lookup.loc[(row[0],metric)]
            assert (val['mean'],val['sd']) == (m,sd)
            assert str(val.dose_printed) == row[1] and val.n == 10
    assert not all_data.duplicated(['sample','outcome']).any()
    assert (all_data.sd > 0).all()
    # Printed original Table 1 against the preserved design, including RC spelling.
    original_herbs = parser.xml_table(XML, 'pone-0112675-t001')[1:]
    assert original_herbs == herbs.astype(str).values.tolist()
    # Table 4 supports direction, but rounded transformed values are not inputs.
    raw_t4 = parser.xml_table(XML, 'pone-0112675-t004')[2:]
    t4 = pd.DataFrame([r[1:] for r in raw_t4],index=SAMPLES,columns=ORDER).astype(float)
    metadata=[]
    for metric,label,meaning in zip(ORDER,LABELS,MEANINGS):
        d=1 if metric in UP else -1
        g=all_data.query('outcome == @metric').set_index('sample')
        assert np.sign(g.loc['Control','mean']-g.loc['Model','mean']) == d
        corr=np.corrcoef(g.loc[SAMPLES,'mean'],t4[metric])[0,1]
        assert np.sign(corr) == d
        metadata.append(dict(outcome=metric,label=label,meaning=meaning,direction=d,
                             unit=g.iloc[0].unit,table4_direction_correlation=corr,
                             control_mean=g.loc['Control','mean'],model_mean=g.loc['Model','mean'],
                             source='Methods 7–8; Results 3; Table 4; Table S1'))
    return all_data, herbs, pd.DataFrame(metadata)
