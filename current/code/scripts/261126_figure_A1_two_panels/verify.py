"""Export and value checks for the two-panel Figure A1.

Export checks (page size, fonts, text bounds, stroke widths) follow
code/scripts/261030_figure2_conditions/verify.py. The moment calculation itself
is unchanged and stays verified by that script.
"""
import json
import re
import subprocess
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'code/scripts/261030_figure2_conditions'))
from model import GRADIENTS, SIGMA, moments, read_original  # noqa: E402

OUT = ROOT/'results/final/261126_figure_A1_two_panels'


def run():
    _, loss = read_original()
    low, high = moments('low'), moments('high')
    # panel a: plotted points and the boundary r = kappa(2 - kappa)
    assert np.isclose(low['kappa'], .5) and np.isclose(low['residual_ratio'], .25)
    assert np.isclose(high['kappa'], .5) and np.isclose(high['residual_ratio'], 1.)
    assert low['residual_ratio'] < low['boundary'] < high['residual_ratio']
    assert np.isclose(low['variance_ratio'], .5) and np.isclose(high['variance_ratio'], 1.25)
    assert np.isclose(low['delta_mean'], .2) and np.isclose(high['delta_mean'], .2)
    k, r = float(loss['kappa']), float(loss['residual_ratio'])
    assert np.isclose(k, .875) and np.isclose(r, .234375) and r < k*(2-k)
    assert np.isclose(float(loss['delta_mean']), -.8)
    assert np.isclose(float(loss['v1'])/float(loss['v0']), .25)
    # panel b: covariance and sensitivity vectors named in the caption
    assert np.allclose(SIGMA, np.diag([.01, .0025]))
    assert [GRADIENTS[x].tolist() for x in ['A', 'low', 'high']] == [[1, 0], [.5, 1], [.5, 2]]
    bounds = json.loads((OUT/'text_bounds.json').read_text())
    width, height = bounds['pixels']
    outside = [t for t in bounds['texts'] if min(t['bounds_px'][:2]) < -.5
               or t['bounds_px'][2] > width+.5 or t['bounds_px'][3] > height+.5]
    assert not outside, outside
    letters = [t['text'] for t in bounds['texts'] if t['text'] in list('abcd')]
    assert letters == ['a', 'b'], letters
    pdf = OUT/'figure_A1.pdf'
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    dims = re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info)
    mm = np.array([float(dims[1]), float(dims[2])])*25.4/72
    assert np.allclose(mm, [183, 86], atol=.02), mm
    fonts = subprocess.check_output(['pdffonts', str(pdf)], text=True)
    assert all(' yes yes yes ' in line for line in fonts.splitlines()[2:]), fonts
    text = subprocess.check_output(['pdftotext', str(pdf), '-'], text=True)
    assert '�' not in text and 'Arrows: sensitivity' in text
    assert 'Centered response' not in text and 'Contribution' not in text
    strokes = [float(x) for x in re.findall(r'stroke-width: ([\d.]+)',
                                            (OUT/'figure_A1.svg').read_text())]
    assert min(strokes) >= .69, min(strokes)
    result = dict(points_match_model=True, panel_letters=letters, pdf_mm=mm.round(3).tolist(),
                  all_fonts_embedded=True, rendered_text_bounds_inside_page=True,
                  role_font_sizes_pt=sorted(set(t['font_pt'] for t in bounds['texts'])),
                  svg_stroke_widths_pt=sorted(set(strokes)),
                  removed_panel_text_absent=True)
    (OUT/'verification.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
