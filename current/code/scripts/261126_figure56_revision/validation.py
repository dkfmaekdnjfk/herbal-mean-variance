"""Data and physical typography checks for the two label revisions."""
from pathlib import Path
import csv
import json
import math
from matplotlib.text import Text

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'obsidian/99_Assets/figures/manuscript_261126'


def compare_figure6_rows(rows):
    source = ROOT / 'results/runs/2611/261111_cnki_fig6/main_v15/fig6_main_v15_plot_data.csv'
    with source.open() as stream:
        baseline = list(csv.DictReader(stream))
    assert len(rows) == len(baseline) == 263
    for actual, original in zip(rows, baseline):
        assert set(actual) == set(original)
        for key, value in actual.items():
            if isinstance(value, (int, float)):
                assert math.isclose(value, float(original[key]), rel_tol=1e-12, abs_tol=1e-12), (key, value)
            else:
                assert str(value) == original[key], (key, value, original[key])


def check_and_record(fig, name, data):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    texts = [t for t in fig.findobj(Text) if t.get_visible() and t.get_text().strip()]
    # Tick labels outside the current limits are not rendered by Matplotlib.
    rendered = []
    for t in texts:
        if t.axes and t not in t.axes.texts and t not in (t.axes.xaxis.label, t.axes.yaxis.label, t.axes.title):
            continue
        bb = t.get_window_extent(renderer)
        assert bb.x0 >= -1 and bb.x1 <= fig.bbox.width + 1, (name, t.get_text(), 'horizontal overflow')
        assert bb.y0 >= -1 and bb.y1 <= fig.bbox.height + 1, (name, t.get_text(), 'vertical overflow')
        rendered.append(t)
    result = dict(size_mm=[round(v*25.4, 3) for v in fig.get_size_inches()],
                  font_sizes_pt=sorted({t.get_fontsize() for t in rendered}),
                  data=data, text_bounds='pass', outputs=['png', 'svg'])
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / 'validation.json'
    record = json.loads(path.read_text()) if path.exists() else {}
    record[name] = result
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
