"""Verify every displayed moment, output sample summary, score and choice against the source."""
import csv
import json
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageOps
from data import OUT, load, curve, numeric, preserved


def main():
    data=load();meta=json.loads((OUT/'metadata.json').read_text())
    points=0;marker_points=0
    alpha_rows=list(csv.DictReader((OUT/'alpha_continuum.csv').open()))
    for name,lines in meta['lines'].items():
        for line in lines:
            gid=line['gid'] or ''
            if name=='d' and gid.startswith('alpha-path-'):
                q,beta=map(float,gid.split('-')[2:])
                rows=[r for r in alpha_rows if float(r['q'])==q and float(r['beta_max'])==beta]
                np.testing.assert_allclose(line['x'],[numeric(r,'mean') for r in rows],atol=0,rtol=0)
                np.testing.assert_allclose(line['y'],[numeric(r,'ratio') for r in rows],atol=0,rtol=0)
                points+=len(rows)
            if name=='d' and gid.startswith('alpha-mark-'):
                q,beta,alpha=map(float,gid.split('-')[2:])
                row=next(r for r in curve(data,alpha,beta) if numeric(r,'q')==q)
                np.testing.assert_allclose(line['x'],[numeric(row,'mean')],atol=1e-13,rtol=0)
                np.testing.assert_allclose(line['y'],[numeric(row,'ratio')],atol=1e-13,rtol=0)
                marker_points+=1
    assert points==len(alpha_rows) and marker_points==16
    z=np.load(OUT/'model_outputs.npz');summary=list(csv.DictReader((OUT/'distribution_summary.csv').open()))
    max_error=0
    for row in summary:
        values=z[f"{row['response']}-{row['index']}"]
        original=next(r for r in curve(data,float(row['alpha']),float(row['beta_max']),row['response'],row['candidate'])
                      if numeric(r,'q')==float(row['q']))
        assert len(values)==32768
        for key,value in [('mean',values.mean()),('var',values.var())]:
            error=abs(value-numeric(original,key));max_error=max(error,max_error)
            assert error<1e-13
        np.testing.assert_allclose(np.quantile(values,[.25,.5,.75]),[float(row[k]) for k in ['q1','median','q3']],atol=1e-14)
        label='e' if row['response']=='K3' else 'f'
        lim=(.035,.47) if label=='e' else (.1,2.8)
        assert values.min()>=lim[0] and values.max()<=lim[1],(label,values.min(),values.max(),lim)
    for label,response in [('e','K3'),('f','input')]:
        rows=[r for r in summary if r['response']==response and r['candidate']=='regulator']
        for bar,row in zip(meta['bar_artists'][label],rows):
            expected=100*(float(row['ratio'])-1)
            assert abs(bar['width']-expected)<1e-12
            assert bar['x']==0
            lim=meta['axes_limits'][label]['x']
            assert lim[0]<=expected<=lim[1]
    a=next(r for r in curve(data,.25,candidate='A') if numeric(r,'q')==.05)
    scores=list(csv.DictReader((OUT/'score_curves.csv').open()))
    for r in scores:
        source=next(x for x in curve(data,.25,candidate=r['candidate']) if numeric(x,'q')==.05)
        lam=float(r['lambda_value'])
        expected=numeric(source,'mean')-numeric(a,'mean')-lam*(numeric(source,'var')-numeric(a,'var'))
        assert abs(float(r['score'])-expected)<1e-14
    choices=list(csv.DictReader((OUT/'choice_display.csv').open()))
    byrow={r['source_row']:r for r in data['choices']}
    for r in choices:
        src=byrow[int(r['source_row'])]
        assert r['winner']==src['winner']
        assert float(r['lo'])==max(1,numeric(src,'lambda_lo'))
        assert float(r['hi'])==min(3000,numeric(src,'lambda_hi'))
    w,h=meta['canvas_pixels']
    outside=[t['text'] for t in meta['text_boxes'] if t['bbox'][0]<0 or t['bbox'][1]<0 or t['bbox'][2]>w or t['bbox'][3]>h]
    assert not outside,outside
    tree=ET.parse(OUT/'figure4_revised.svg');root=tree.getroot();ns={'s':'http://www.w3.org/2000/svg'}
    images=root.findall('.//s:image',ns);texts=root.findall('.//s:text',ns)
    assert not images
    hashes=preserved()
    im=Image.open(OUT/'verification/preview_120dpi.png').convert('RGB')
    ImageOps.grayscale(im).save(OUT/'verification/grayscale.png')
    from colorspacious import cspace_convert
    arr=np.asarray(im,dtype=float)/255
    for name,typ in [('protan','protanomaly'),('deutan','deuteranomaly')]:
        rgb=cspace_convert(arr,{'name':'sRGB1+CVD','cvd_type':typ,'severity':100},'sRGB1')
        Image.fromarray((np.clip(rgb,0,1)*255).astype('uint8')).save(OUT/f'verification/{name}.png')
    result=dict(source_rows_loaded=data['loaded_rows'],mean_variance_curve_points=points,
                original_alpha_marker_points=marker_points,
                distribution_settings=len(summary),points_per_distribution=32768,
                maximum_mean_variance_error=max_error,all_distribution_values_in_axes=True,
                variance_change_bars=8,variance_change_bar_widths_verified=True,
                score_points=len(scores),choice_intervals=len(choices),text_outside_canvas=outside,
                svg_text_elements=len(texts),svg_raster_images=len(images),preserved_hashes=len(hashes),
                size_mm=meta['size_mm'],original_sources_unchanged=True)
    (OUT/'verification/checks.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))


if __name__=='__main__':main()
