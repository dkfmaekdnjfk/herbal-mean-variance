"""Independent quadrature, contour projection and actual-export checks."""
import csv
import json
import re
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
from model import OUT, SIGMA, GRADIENTS, MEANS, read_original


def run():
    original,loss=read_original()
    with (OUT/'cases.csv').open() as handle:
        cases=list(csv.DictReader(handle))
    x,w=np.polynomial.legendre.leggauss(24)
    xx,zz=np.meshgrid(x*np.sqrt(3),x*np.sqrt(3),indexing='ij')
    weight=np.outer(w,w)/4
    f0=.4+.1*xx
    v0=np.sum(weight*(f0-.4)**2)
    max_error=0.
    contour=np.genfromtxt(OUT/'covariance_contour.csv',delimiter=',',names=True)
    xy=np.column_stack([contour['xi1'],contour['xi2']])
    assert np.allclose(np.einsum('ij,jk,ik->i',xy,np.linalg.inv(SIGMA),xy),1)
    projections={}
    for row in cases:
        key=row['case'];g=GRADIENTS[key]
        response=MEANS[key]+g[0]*.1*xx+g[1]*.05*zz
        mu=np.sum(weight*response)
        variance=np.sum(weight*(response-mu)**2)
        change=response-f0;dm=np.sum(weight*change)
        vd=np.sum(weight*(change-dm)**2)
        cov=np.sum(weight*(f0-.4)*(change-dm))
        assert np.isclose(variance-v0,vd+2*cov,atol=1e-14)
        for field,value in [('mean',mu),('variance',variance),('var_delta',vd),
                            ('delta_mean',dm),('cov_base_delta',cov)]:
            error=abs(float(row[field])-value);max_error=max(max_error,error)
            assert error<1e-13,(key,field,error)
        assert 0<float(row['support_min'])<float(row['support_max'])<1
        projection=xy@g;sd=np.sqrt(g@SIGMA@g)
        assert np.isclose(projection.max(),sd,rtol=3e-5)
        assert np.isclose(projection.min(),-sd,rtol=3e-5)
        projections[key]=dict(sd=float(sd),contour_projection_max=float(projection.max()),
                              ratio=float(variance/v0))
    low,high=cases[1:]
    assert float(low['residual_ratio'])<float(low['boundary'])
    assert float(high['residual_ratio'])>float(high['boundary'])
    assert float(loss['delta_mean'])<0 and float(loss['v1'])<float(loss['v0'])
    assert .2-.1*np.sqrt(3)>0
    bounds=json.loads((OUT/'text_bounds.json').read_text())
    width,height=bounds['pixels'];outside=[]
    for text in bounds['texts']:
        x0,y0,x1,y1=text['bounds_px']
        if min(x0,y0)<-.5 or x1>width+.5 or y1>height+.5:outside.append(text)
    assert not outside,outside
    svg=ET.parse(OUT/'figure2.svg').getroot()
    info=subprocess.check_output(['pdfinfo',str(OUT/'figure2.pdf')],text=True)
    dims=re.search(r'Page size:\s+([\d.]+) x ([\d.]+)',info)
    mm=np.array([float(dims[1]),float(dims[2])])*25.4/72
    assert np.allclose(mm,[183,145],atol=.02),mm
    fonts=subprocess.check_output(['pdffonts',str(OUT/'figure2.pdf')],text=True)
    assert all(' yes yes yes ' in line for line in fonts.splitlines()[2:]),fonts
    text=subprocess.check_output(['pdftotext',str(OUT/'figure2.pdf'),'-'],text=True)
    assert '\ufffd' not in text and 'Arrows: sensitivity' in text
    svg_source=(OUT/'figure2.svg').read_text()
    strokes=[float(x) for x in re.findall(r'stroke-width: ([\d.]+)',svg_source)]
    assert min(strokes)>=.69,(min(strokes),sorted(set(strokes)))
    result=dict(exact_moment_max_error=max_error,quadrature_order=24,
                original_figure_connection_rows_checked=len(original),all_cases_bounded=True,
                low_added_contribution_positive_everywhere=True,
                mean_loss_point_fails_mean_gate=True,
                covariance_contour_mahalanobis_squared=1,projection=projections,
                pdf_mm=mm.tolist(),all_fonts_embedded=True,
                rendered_text_bounds_inside_page=True,
                role_font_sizes_pt=sorted(set(t['font_pt'] for t in bounds['texts'])),
                svg_stroke_widths_pt=sorted(set(strokes)),
                svg_page=dict(width=svg.attrib['width'],height=svg.attrib['height']),
                preflight='PyMuPDF unavailable; Poppler PDF size/fonts/text and SVG strokes/text bounds used',
                scientific_scope='Hypothetical affine examples; boundary is an exact output identity')
    (OUT/'verification/numerical_and_export_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':run()
