"""Render final PDFs; inspect publication metadata and RGB-approximate color proofs."""
from pathlib import Path
import json,subprocess
import numpy as np
from PIL import Image
from model import OUT

NAMES=['figure2']
MATRICES={
 'protan':np.array([[.567,.433,0],[.558,.442,0],[0,.242,.758]]),
 'deutan':np.array([[.625,.375,0],[.7,.3,0],[0,.3,.7]])}


def run():
    dest=OUT/'verification';dest.mkdir(exist_ok=True);meta={}
    for name in NAMES:
        pdf=OUT/f'{name}.pdf';prefix=dest/f'{name}_150dpi'
        subprocess.run(['pdftoppm','-r','150','-singlefile','-png',str(pdf),str(prefix)],check=True)
        info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
        fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True)
        text=subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
        assert 'Variance' in text or 'covariance' in text.lower()
        rgb=Image.open(str(prefix)+'.png').convert('RGB');arr=np.asarray(rgb)/255.
        rgb.convert('L').save(dest/f'{name}_gray.png')
        for key,matrix in MATRICES.items():
            proof=np.clip(arr@matrix.T,0,1)
            Image.fromarray(np.uint8(proof*255)).save(dest/f'{name}_{key}.png')
        meta[name]={'pdfinfo':info,'pdffonts':fonts,'pdf_text_characters':len(text),
                    'proof_pixels':list(rgb.size),'color_vision_model':'RGB matrix approximation, not clinical simulation'}
    (dest/'pdf_and_proof_checks.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
    print('Final PDF renders, embedded font metadata, grayscale and approximate protan/deutan proofs saved')


def compare_references():
    dest=OUT/'verification'
    reference=OUT.parents[2]/'results/final/261028_three_herbal_models/figure1_mean_variance.pdf'
    prefix=dest/'reference_bold_150dpi'
    subprocess.run(['pdftoppm','-r','150','-singlefile','-png',str(reference),str(prefix)],check=True)
    final=Image.open(dest/'figure2_150dpi.png').convert('RGB')
    bold=Image.open(str(prefix)+'.png').convert('RGB')
    # Both are rendered at 150 dpi; their physical sizes remain in proportion.
    sheet=Image.new('RGB',(final.width+bold.width+30,max(final.height,bold.height)), 'white')
    sheet.paste(final,(0,0));sheet.paste(bold,(final.width+30,0))
    sheet.save(dest/'bold_reference_comparison.png')
    ref=Image.open(dest/'reference_garderes2024_fig6.png').convert('RGB')
    # A reference display comparison only; no values are extracted from this crop.
    reference_panel=ref.crop((1180,520,2000,1240))
    ours=final.crop((5,370,1070,735))
    target_width=1065
    reference_panel=reference_panel.resize((target_width,round(reference_panel.height*target_width/reference_panel.width)))
    canvas=Image.new('RGB',(target_width,max(ours.height,reference_panel.height)+ours.height+20),'white')
    canvas.paste(reference_panel,(0,0));canvas.paste(ours,(0,reference_panel.height+20))
    canvas.save(dest/'garderes_geometry_comparison.png')


if __name__=='__main__':
    run()
    compare_references()
