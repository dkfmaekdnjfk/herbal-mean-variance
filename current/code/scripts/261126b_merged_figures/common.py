"""Shared layout, import and record helpers for the merged 261126b figures.

Scaffolding only: the plotting logic stays in the scripts that are imported here.
Text roles (pt): panel letter 12, title and axis label 10, tick, legend and in-panel text 9, footer 8.
"""
import hashlib
import json
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.text import Text

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPTS = ROOT / 'code/scripts'
FIG4_DIR = SCRIPTS / '261124_figure4_reference_draft'
FIG4_OUT = ROOT / 'results/final/261124_figure4_reference_draft'
FIG6_DIR = SCRIPTS / '261126_figure56_revision'
OUT = ROOT / 'obsidian/99_Assets/figures/manuscript_261126b'
WIDTH_MM = 183
LETTER, BODY, SMALL, FOOT = 12, 10, 9, 8
LW_AXIS, LW_DATA, LW_REF = 1.2, 2.4, 1.1
MODEL_RC = {'font.size': SMALL, 'axes.labelsize': BODY, 'axes.titlesize': BODY,
            'xtick.labelsize': SMALL, 'ytick.labelsize': SMALL, 'legend.fontsize': SMALL,
            'axes.linewidth': LW_AXIS, 'xtick.major.width': LW_AXIS, 'ytick.major.width': LW_AXIS,
            'xtick.minor.width': LW_REF, 'ytick.minor.width': LW_REF, 'hatch.linewidth': .8}

sys.path.insert(0, str(SCRIPTS))
from _figstyle import apply_style, finalize  # noqa: E402


def start(height_mm):
    apply_style()
    plt.rcParams.update({'savefig.bbox': None, 'svg.fonttype': 'none',
                         'figure.facecolor': 'white', 'savefig.facecolor': 'white'})
    fig = plt.figure(figsize=(WIDTH_MM / 25.4, height_mm / 25.4))
    fig.canvas.draw()
    return fig


def model_modules():
    """Figure 4 model panels. Their `data` module name collides with 261111_cnki_fig6/data.py,
    so the name is released after the functions have bound what they need."""
    sys.path.insert(0, str(FIG4_DIR))
    import data as model_data
    import alpha_continuum
    import merged_layout
    import inside_layout
    import mechanism
    import selection
    sys.path.remove(str(FIG4_DIR))
    sys.modules.pop('data')
    from types import SimpleNamespace
    return SimpleNamespace(data=model_data, alpha_continuum=alpha_continuum, merged_layout=merged_layout,
                           inside_layout=inside_layout, mechanism=mechanism, selection=selection)


def cached(name, text_keys=(), int_keys=()):
    """Read a table saved by the 261124 run; nothing is recomputed or rewritten there."""
    import csv
    with (FIG4_OUT / name).open() as stream:
        return [{k: (v if k in text_keys else int(v) if k in int_keys else float(v))
                 for k, v in row.items()} for row in csv.DictReader(stream)]


def model_sources():
    """Hashes recorded when the 261124 Figure 4 was fixed: model code and the 261031 moment tables.
    The recorded list also names the 261110 manuscript, which has been edited since and is not an input here."""
    recorded = json.loads((FIG4_OUT / 'preserved_sources.json').read_text())
    kept = {name: digest for name, digest in recorded.items() if not name.startswith('obsidian/')}
    for name, digest in kept.items():
        assert sha(ROOT / name) == digest, name
    return kept


def box(fig, x, y, w, h):
    """Axes from millimetres measured from the lower-left canvas corner."""
    height = fig.get_size_inches()[1] * 25.4
    return fig.add_axes([x / WIDTH_MM, y / height, w / WIDTH_MM, h / height])


def heading(fig, x, y, letter, title=''):
    """Bold panel letter with the title on the same baseline (layout of the 261126 Figure 6)."""
    height = fig.get_size_inches()[1] * 25.4
    fig.text(x / WIDTH_MM, y / height, letter, fontsize=LETTER, fontweight='bold', va='bottom')
    if title:
        fig.text((x + 7.3) / WIDTH_MM, y / height, title, fontsize=BODY, va='bottom')


def footer(fig, lines):
    """_figstyle.finalize footer at the 8 pt used by the 261124 Figure 4 and 261029 Figure 8."""
    kept = [ax.get_position().frozen() for ax in fig.axes]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        finalize(fig, '\n'.join(lines), height_in=.1)
    for ax, position in zip(fig.axes, kept):
        ax.set_position(position)
    note = fig.texts[-1]
    height = fig.get_size_inches()[1] * 25.4
    note.set(fontsize=FOOT, color='.2', wrap=False, linespacing=1.25)
    note.set_position((4.6 / WIDTH_MM, 2.2 / height))
    return note


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record(fig, name, data):
    """Check every drawn text against the canvas, then save PNG, SVG and one validation entry."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    sizes, boxes = set(), []
    for item in fig.findobj(Text):
        if not (item.get_visible() and item.get_text().strip()):
            continue
        if item.axes and item not in item.axes.texts and item not in (
                item.axes.xaxis.label, item.axes.yaxis.label, item.axes.title):
            continue   # tick labels outside the limits are not rendered
        bb = item.get_window_extent(renderer)
        assert bb.x0 >= -1 and bb.x1 <= fig.bbox.width + 1, (name, item.get_text(), 'horizontal overflow')
        assert bb.y0 >= -1 and bb.y1 <= fig.bbox.height + 1, (name, item.get_text(), 'vertical overflow')
        sizes.add(float(item.get_fontsize()))
        boxes.append(dict(text=item.get_text(), pt=float(item.get_fontsize()),
                          bbox_px=[round(v, 1) for v in bb.extents]))
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ('png', 'svg'):
        fig.savefig(OUT / f'{name}.{ext}', dpi=300)
    size = [round(v * 25.4, 3) for v in fig.get_size_inches()]
    path = OUT / 'validation.json'
    log = json.loads(path.read_text()) if path.exists() else {}
    log[name] = dict(size_mm=size, font_sizes_pt=sorted(sizes), text_bounds='pass',
                     axes_mm={k: [round(v, 2) for v in b] for k, b in data.pop('axes_mm').items()},
                     png_sha256=sha(OUT / f'{name}.png'), data=data)
    path.write_text(json.dumps(log, ensure_ascii=False, indent=2) + '\n')
    (HERE / 'text_bounds').mkdir(exist_ok=True)
    (HERE / 'text_bounds' / f'{name}.json').write_text(json.dumps(boxes, ensure_ascii=False, indent=1) + '\n')
    return size
