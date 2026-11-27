"""Check unchanged moments, conditional ranges, output files and targeted Word edits."""
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from numpy.polynomial.legendre import leggauss
from PIL import Image, ImageDraw, ImageOps
from colorspacious import cspace_convert
from docx import Document
from docx.oxml.ns import qn
from pypdf import PdfReader
import pymupdf
from data import ROOT, OUT, SOURCE, load


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def numerical():
    cases,ranges,components=load()
    z,w=leggauss(24);z=z*np.sqrt(3);w=w/2
    x,y=np.meshgrid(z,z,indexing='ij');weights=np.outer(w,w)
    f0=.4+.1*x; errors=[]
    for key,coefficient in [('low',.05),('high',.10)]:
        delta=.2-.05*x+coefficient*y;f1=f0+delta
        mean=lambda a:float(np.sum(a*weights))
        var=lambda a:mean((a-mean(a))**2)
        calc={'mean':mean(f1),'variance':var(f1),'var_delta':var(delta),
              'cov_base_delta':mean((f0-mean(f0))*(delta-mean(delta)))}
        for name,value in calc.items():errors.append(abs(value-cases[key][name]))
        curve=[r for r in ranges if r['case']==key]
        for row in curve:
            expected=.4-.5*row['f0']
            assert np.isclose(row['mean_delta'],expected)
            assert np.isclose(row['upper']-expected,coefficient*np.sqrt(3))
            assert np.isclose(expected-row['lower'],coefficient*np.sqrt(3))
    assert max(errors)<1e-13
    settings=json.loads((OUT/'settings.json').read_text())
    for path,digest in settings['inputs'].items():assert sha(ROOT/path)==digest
    return dict(case_rows=3,range_rows=len(ranges),component_rows=len(components),
                quadrature_order_per_dimension=24,max_moment_error=max(errors),
                original_inputs_unchanged=True)


def proofs():
    folder=OUT/'verification'
    path=folder/'pdf-render/page-1.png';base=Image.open(path).convert('RGB')
    pixels=np.asarray(base)/255.
    gray=ImageOps.grayscale(base).convert('RGB');gray.save(folder/'figure2_gray.png')
    panels=[base,gray]
    for kind in ['protanomaly','deuteranomaly']:
        converted=cspace_convert(pixels,{'name':'sRGB1+CVD','cvd_type':kind,'severity':100},'sRGB1')
        im=Image.fromarray(np.uint8(np.clip(converted,0,1)*255));im.save(folder/f'figure2_{kind}.png')
        panels.append(im)
    w,h=base.size;sheet=Image.new('RGB',(w*2,h*2),'white')
    for i,p in enumerate(panels):sheet.paste(p,((i%2)*w,(i//2)*h))
    sheet.save(folder/'color_proof.png')
    # Compare at the same whole-figure width with the current adjacent biological figure.
    neighbor=Image.open(ROOT/'results/final/261029_case_figures/figure6.png').convert('RGB')
    neighbor=neighbor.resize((w,round(neighbor.height*w/neighbor.width)))
    comparison=Image.new('RGB',(w*2,max(h,neighbor.height)+30),'white')
    comparison.paste(base,(0,30));comparison.paste(neighbor,(w,30))
    draw=ImageDraw.Draw(comparison);draw.text((10,8),'Revised Figure 2',fill='black')
    draw.text((w+10,8),'Current Figure 3 at the same width',fill='black')
    comparison.save(folder/'neighbor_comparison.png')
    reference=Image.open('/tmp/np-theory.yVSwY0/gove_ed1.png').convert('RGB').crop((285,80,535,180))
    reference=reference.resize((500,200))
    a=base.crop((0,0,w,round(h*.33)))
    sheet=Image.new('RGB',(w, a.height+240),'white');sheet.paste(a,(0,0))
    sheet.paste(reference,(round(w*.35),a.height+25))
    ImageDraw.Draw(sheet).text((10,a.height+4),'Gove 2023 Extended Data Fig. 1a: mean +/-2 SD (reference)',fill='black')
    sheet.save(folder/'gove_panel_a_comparison.png')


def manuscript():
    folder=ROOT/'obsidian/01_Paper'
    name='통합 원고 이론 통합안 261110 본초 배합의 효능과 안정성'
    md=folder/(name+'.md');word=folder/(name+'.docx')
    text=md.read_text();main=text.split('# References')[0].split('## SF6')[0]
    for symbol in [r'\kappa',r'\eta_b',r'\tau_b',r'\delta_b',r'V_0']:
        assert symbol not in main,symbol
    assert '261112_figure2_three_panels/figure2.png' in text
    for tag in ['1','2','3','4']:assert text.count('\\tag{'+tag+'}')==1
    assert '식 (6)' not in text and r'\tag{6}' not in text
    doc=Document(word);backup=OUT/'before'/word.name
    before=Document(backup)
    newparas=[str(p._p.xml) for p in doc.paragraphs]
    assert len(doc.inline_shapes)==len(before.inline_shapes)==8
    with ZipFile(backup) as z0,ZipFile(word) as z1:
        files=[n for n in z0.namelist() if n.startswith('word/media/')]
        changed=[n for n in files if z0.read(n)!=z1.read(n)]
        assert changed==['word/media/rId63.png'],changed
        assert hashlib.sha256(z1.read(changed[0])).hexdigest()==sha(OUT/'figure2.png')
        assert z0.read('word/footnotes.xml')==z1.read('word/footnotes.xml')
    # Quantify actual math labels instead of relying on Markdown only.
    labels=[n.text for p in doc.paragraphs for n in p._p.findall('.//'+qn('m:t'))]
    for tag in ['(1)','(2)','(3)','(4)']:assert labels.count(tag)==1,(tag,labels.count(tag))
    assert '(5)' not in labels and '(6)' not in labels
    render=json.loads((OUT/'verification/render.json').read_text())
    assert sha(word)==render['word_sha256'],'Word changed after rendering'
    pdf=Path(render['rendered_pdf']);pages=PdfReader(pdf).pages
    textpages=[p.extract_text() or '' for p in pages]
    assert any('How an add-on' in t and 'covariance term' in t for t in textpages)
    return dict(word_sha256=sha(word),markdown_sha256=sha(md),pdf_sha256=sha(pdf),
                pdf_pages=len(pages),math_labels=['1','2','3','4'],images=8,
                only_figure2_image_changed=True,footnotes_unchanged=True,
                main_kappa_residual_symbols_removed=True)


def main():
    results={'numerical':numerical(),'manuscript':manuscript()}
    proofs()
    results['color_simulation']='Colorspacious Machado protanomaly/deuteranomaly, severity 100'
    (OUT/'verification/final_checks.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))

if __name__=='__main__':main()
