"""Figure A1 with two panels: variance-reduction boundary and covariance geometry.

Panel drawing functions and the model are imported unchanged from
code/scripts/261030_figure2_conditions (plot.py: success_boundary, geometry;
model.py: moments, read_original). Only the panel selection, panel letters,
canvas size, footer and output paths are set here. The 261030 outputs are not
rewritten.
"""
import hashlib
import json
import sys
import warnings
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT/'code/scripts/261030_figure2_conditions'
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(ROOT/'code/scripts'))
from model import GRADIENTS, SIGMA, SOURCE, moments, read_original  # noqa: E402
from plot import STYLE, success_boundary, geometry  # noqa: E402
from _figstyle import apply_style, C_WHITE, finalize  # noqa: E402

OUT = ROOT/'results/final/261126_figure_A1_two_panels'
EXPORT = ROOT/'obsidian/99_Assets/figures/manuscript_261126/figure_A1.png'
WIDTH_MM, HEIGHT_MM = 183, 86


def inputs():
    """Same values as model.prepare(), without writing into the 261030 folder."""
    _, loss = read_original()
    cases = [moments(key) for key in GRADIENTS]
    kappa = np.linspace(-.1, 2.1, 881)
    angle = np.linspace(0, 2*np.pi, 721)
    contour = np.column_stack([.1*np.cos(angle), .05*np.sin(angle)])
    return cases, loss, kappa, contour


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    cases, loss, kappa, contour = inputs()
    with plt.rc_context():
        apply_style()
        plt.rcParams.update({'axes.labelsize': STYLE['axis_label_pt'],
            'axes.titlesize': STYLE['axis_label_pt'], 'font.size': STYLE['axis_label_pt'],
            'xtick.labelsize': STYLE['tick_legend_pt'],
            'ytick.labelsize': STYLE['tick_legend_pt'],
            'legend.fontsize': STYLE['tick_legend_pt'],
            'axes.linewidth': STYLE['axis_stroke_pt'],
            'xtick.major.width': STYLE['axis_stroke_pt'],
            'ytick.major.width': STYLE['axis_stroke_pt'],
            'mathtext.fontset': 'dejavusans', 'svg.fonttype': 'none', 'savefig.bbox': None})
        fig, axs = plt.subplots(1, 2, figsize=(WIDTH_MM/25.4, HEIGHT_MM/25.4))
        success_boundary(axs[0], cases, loss, kappa)
        axs[0].texts[-1].set_text('a')
        geometry(axs[1], contour)
        axs[1].texts[-1].set_text('b')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            finalize(fig, 'Same A dose; hypothetical examples. f0 = A; f1 = A+B; Δ = f1 − f0. '
                          'Added B dose is fixed; residual transmission varies.',
                     params='Mean: δ = E[Δ] ≥ 0. Variance: Var(Δ) + 2 Cov(f0, Δ) < 0. Higher f is beneficial.\n'
                     'a: κ = −Cov(f0, Δ)/V0; r = Var(Δ)/V0 − κ².\n'
                     'b: covariance contour, not support/CI; arrows = 0.07 × sensitivity, not observations.',
                     height_in=.62)
        fig.texts[-1].set_fontsize(9)
        fig.texts[-1].set_color('0.25')
        fig.subplots_adjust(left=.11, right=.965, top=.90, bottom=.385, wspace=.54)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        boxes = []
        for text in fig.findobj(plt.Text):
            if text.get_visible() and text.get_text():
                bb = text.get_window_extent(renderer)
                boxes.append(dict(text=text.get_text(), font_pt=text.get_fontsize(),
                                  bounds_px=[bb.x0, bb.y0, bb.x1, bb.y1]))
        (OUT/'text_bounds.json').write_text(json.dumps(
            dict(pixels=fig.canvas.get_width_height(), texts=boxes), indent=2,
            ensure_ascii=False)+'\n')
        for ext in ['pdf', 'svg', 'png']:
            fig.savefig(OUT/f'figure_A1.{ext}', dpi=300, bbox_inches=None, facecolor=C_WHITE)
        plt.close(fig)
    EXPORT.write_bytes((OUT/'figure_A1.png').read_bytes())
    points = [dict(case=c['case'], kappa=c['kappa'], residual_ratio=c['residual_ratio'],
                   boundary=c['boundary'], delta_mean=c['delta_mean'],
                   variance_ratio=c['variance_ratio'], g1=float(c['g1']), g2=float(c['g2']))
              for c in cases]
    points.append(dict(case='mean_loss', kappa=float(loss['kappa']),
                       residual_ratio=float(loss['residual_ratio']),
                       delta_mean=float(loss['delta_mean']),
                       variance_ratio=float(loss['v1'])/float(loss['v0'])))
    sources = [SOURCE, ROOT/'code/scripts/_figstyle.py', SRC/'model.py', SRC/'plot.py',
               Path(__file__)]
    settings = dict(hypothetical=True, panels=dict(a='261030 panel b (success_boundary)',
                                                   b='261030 panel c (geometry)'),
                    removed='261030 panels a (budget) and d (projection)',
                    covariance=SIGMA.tolist(), width_mm=WIDTH_MM, height_mm=HEIGHT_MM,
                    style=dict(STYLE, footer_pt=9), points=points,
                    export=str(EXPORT.relative_to(ROOT)),
                    hashes={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in sources},
                    output_sha256={f'figure_A1.{e}': hashlib.sha256(
                        (OUT/f'figure_A1.{e}').read_bytes()).hexdigest() for e in ['pdf', 'png']})
    (OUT/'settings.json').write_text(json.dumps(settings, indent=2, ensure_ascii=False)+'\n')
    print(OUT/'figure_A1.pdf')


if __name__ == '__main__':
    run()
