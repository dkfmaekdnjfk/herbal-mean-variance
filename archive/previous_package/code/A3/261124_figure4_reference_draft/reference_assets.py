"""Preserve full source images and make disclosed panel excerpts, without reading graph values."""
from pathlib import Path
import hashlib
import json
from PIL import Image
from data import OUT


def prepare():
    refs=OUT/'references'
    crops=[('thattai_page6.png','thattai_fig4a.png',(585,87,880,324)),
           ('bauder_page12.png','bauder_fig3.png',(498,108,844,450)),
           ('krzywinski2014_fig4.jpg','krzywinski_fig4c.png',(731,0,1050,365)),
           ('yaesoubi2024_fig1.jpg','yaesoubi_fig1d.png',(365,333,729,655)),
           ('nirs2009_page.png','greve2009_fig2.png',(520,857,1125,1148)),
           ('bosia2012_fig5.jpg','bosia2012_fig5a.png',(0,0,610,545))]
    rows=[]
    for source,name,box in crops:
        im=Image.open(refs/source)
        assert box[2]<=im.width and box[3]<=im.height,(name,im.size)
        im.crop(box).save(refs/name)
        rows.append(dict(source=source,output=name,pixel_crop=box,original_size=im.size))
    (OUT/'reference_crops.json').write_text(json.dumps(rows,indent=2))
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in refs.iterdir() if p.is_file()}
    (OUT/'reference_hashes.json').write_text(json.dumps(hashes,indent=2))


if __name__=='__main__':prepare()
