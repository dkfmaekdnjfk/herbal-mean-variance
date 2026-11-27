"""Render final PDFs; inspect publication metadata and RGB-approximate color proofs."""
from pathlib import Path
import json,subprocess
import numpy as np
from PIL import Image
from analyze import OUT

NAMES=['figure7_candidates','success_regions','exposure_geometry','geometry_variance']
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


if __name__=='__main__':run()
