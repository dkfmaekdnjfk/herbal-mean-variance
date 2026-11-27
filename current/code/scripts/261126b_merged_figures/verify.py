"""Checks for the merged Figure 4 and 5: values against the source tables, panel inventory,
physical size, text roles, untouched sources, and review renders (print scale, colour vision, grey).

Review renders go to the folder given as argv[1] (a scratch folder); only verification.json is kept here.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

import common
from common import ROOT, OUT, HERE, WIDTH_MM, sha

TEXT_WIDTH_MM, HEIGHT_CAP_MM = 132, 150      # thesis_style.py: B5 text width and figure height cap
# Machado, Oliveira & Fernandes 2009, severity 1.0, applied to linear RGB.
CVD = {'protan': [[.152286, 1.052583, -.204868], [.114503, .786281, .099216], [-.003882, -.048116, 1.051998]],
       'deutan': [[.367322, .860646, -.227968], [.280085, .672501, .047413], [-.011820, .042940, .968881]]}


def svg_texts(name):
    body = (OUT / f'{name}.svg').read_text()
    size = re.search(r'<svg[^>]*width="([\d.]+)pt" height="([\d.]+)pt"', body)
    tags = [(a, re.sub(r'<[^>]+>', '', t).strip()) for a, t in re.findall(r'<text([^>]*)>(.*?)</text>', body, flags=re.S)]
    letters = [t for a, t in tags if 'font-weight: 700' in a and len(t) == 1]     # bold 12 pt panel letters, drawing order
    return [float(v) * 25.4 / 72 for v in size.groups()], [t for _, t in tags], letters


def check_figure4(log):
    model_data = common.model_modules().data
    data = model_data.load()
    entry = log['figure_4']
    # b: the saved path rows at the four marked α equal the 261031 moment table.
    paths = common.cached('alpha_continuum.csv', text_keys=('original_source_row',))
    marked = 0
    for row in paths:
        if row['alpha'] in model_data.ALPHAS:
            old = next(x for x in model_data.curve(data, row['alpha'], row['beta_max'])
                       if model_data.numeric(x, 'q') == row['q'])
            for key in ('mean', 'var', 'ratio'):
                assert abs(row[key] - model_data.numeric(old, key)) < 1e-13
            marked += 1
    assert marked == 16 and len(paths) == entry['data']['alpha_path_rows']
    # c: the eight bars equal 100 x (ratio - 1) of the moment table rows they cite.
    summary = common.cached('distribution_summary.csv', text_keys=('response', 'candidate'),
                            int_keys=('index', 'source_row', 'n_points', 'values_outside_whiskers'))
    moments = {r['source_row']: r for r in data['moments']}
    bars = entry['data']['bar_percent']
    assert len(bars) == 8
    for row in summary:
        if row['candidate'] == 'regulator':
            key = f"{row['response']}-{row['alpha']:g}-{row['beta_max']:g}"
            source = moments[row['source_row']]
            assert abs(bars[key] - 100 * (float(source['ratio']) - 1)) < 1e-9, key
    # d-i: 263 points, same axes size as the 261126 Figure 6, same counts as its validation record.
    assert entry['data']['points'] == 263
    assert entry['data']['scatter_axes_mm'] == entry['data']['former_scatter_axes_mm']
    former = json.loads((ROOT / 'obsidian/99_Assets/figures/manuscript_261126/validation.json').read_text())['figure_6']['data']['sets']
    for sid, now in entry['data']['sets'].items():
        was = former[sid]
        assert now['former_panel'] == was['panel']
        for key in ('points', 'quadrants', 'contrasts', 'outcomes', 'n_per_group', 'quadrants_by_herb'):
            assert now[key] == was[key], (sid, key)
        assert [list(now['x_limits']), list(now['y_limits'])] == [list(was['x_limits']), list(was['y_limits'])], sid
    size, texts, letters = svg_texts('figure_4')
    assert letters == list('abcdefghi'), letters
    assert not any('Counts by quadrant' in t or 'does the spread' in t for t in texts)   # former 6a is absent
    assert not any(t in ('Exposure → regulation', 'Absorption regulation', 'Selection switches') for t in texts)
    return dict(svg_size_mm=[round(v, 2) for v in size], trajectory_marked_points=marked, bars=8, scatter_points=263)


def check_figure5(log):
    entry = log['figure_5']['data']
    source = ROOT / 'results/final/261025_cxc_mean_variance'
    mom = pd.read_csv(source / 'moments.csv')
    for outcome, key, names in (('WBV150', 'viscosity', [f'S{i}' for i in range(1, 10)]), ('RCEI', 'rcei', ['S2', 'S5', 'S3'])):
        table = mom.query('outcome == @outcome').set_index('sample')
        assert list(entry['compound_xueshuantong'][key]) == names
        for name in names:
            for field in ('mean', 'variance'):
                assert abs(entry['compound_xueshuantong'][key][name][field] - table.loc[name, field]) < 1e-9
    assert [r[0] for r in entry['compound_xueshuantong']['intervals']] == ['S2', 'S5', 'S3']
    freq = np.array(entry['compound_xueshuantong']['selection_frequency_percent'])
    assert freq.shape == (9, 3) and np.allclose(freq.sum(axis=0), 100, atol=1e-4)
    # a-b: switch λ and the 21 winning intervals equal the saved 261031 table.
    with (HERE / 'tables/choice_display.csv').open() as stream:
        shown = pd.read_csv(stream)
    assert len(shown) == 21 == len(entry['choice_bands'])
    saved = pd.read_csv(common.FIG4_OUT / 'choice_display.csv')
    assert shown.equals(saved)
    assert pd.read_csv(HERE / 'tables/score_curves.csv').equals(pd.read_csv(common.FIG4_OUT / 'score_curves.csv'))
    size, texts, letters = svg_texts('figure_5')
    assert letters == list('abcdef'), letters
    return dict(svg_size_mm=[round(v, 2) for v in size], switch_lambda=entry['switch_lambda'],
                choice_bands=21, viscosity_points=9, rcei_points=3)


def roles(name, log):
    """Every text is one of the four roles; each role has one size in the whole figure."""
    sizes = log[name]['font_sizes_pt']
    assert set(sizes) <= {8.0, 9.0, 10.0, 12.0}, sizes
    return sizes


def print_scale(name, log):
    w, h = log[name]['size_mm']
    scale = min(TEXT_WIDTH_MM / w, HEIGHT_CAP_MM / h)
    return dict(scale=round(scale, 3), printed_mm=[round(w * scale, 1), round(h * scale, 1)],
                printed_pt={f'{pt:g}': round(pt * scale, 2) for pt in log[name]['font_sizes_pt']})


def renders(name, info, folder):
    image = Image.open(OUT / f'{name}.png').convert('RGB')
    px = [round(v / 25.4 * 150) for v in info['printed_mm']]
    image.resize(px, Image.LANCZOS).save(folder / f'{name}_print_150dpi.png')
    small = image.resize([v // 2 for v in image.size], Image.LANCZOS)
    rgb = np.asarray(small, float) / 255
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    for kind, matrix in CVD.items():
        out = np.clip(linear @ np.array(matrix).T, 0, 1)
        out = np.where(out <= .0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - .055)
        Image.fromarray((out * 255).round().astype('uint8')).save(folder / f'{name}_{kind}.png')
    small.convert('L').save(folder / f'{name}_grey.png')


def untouched():
    """Sources of this track are read-only. Several of these folders are not tracked by git, so the check is the
    newest modification time (cache folders excluded) against the start of this work, 2026-11-26 16:13 KST."""
    from datetime import datetime
    start = datetime(2026, 11, 26, 16, 13).timestamp()
    paths = ['results/final/261124_figure4_reference_draft', 'results/final/261029_cxc_figure8_rcei',
             'results/final/261025_cxc_mean_variance', 'results/final/261031_beta_ablation',
             'results/runs/2611/261111_cnki_fig6', 'obsidian/99_Assets/figures/manuscript_261126',
             'obsidian/99_Assets/figures/manuscript_261110', 'code/scripts/261124_figure4_reference_draft',
             'code/scripts/261126_figure56_revision', 'code/scripts/261029_cxc_figure8_rcei', 'code/scripts/261111_cnki_fig6']
    newest = {}
    for name in paths:
        files = [f for f in (ROOT / name).rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name != '.DS_Store']
        latest = max(files, key=lambda f: f.stat().st_mtime)
        assert latest.stat().st_mtime < start, latest
        newest[name] = datetime.fromtimestamp(latest.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
    return newest


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    log = json.loads((OUT / 'validation.json').read_text())
    result = dict(figure_4=check_figure4(log), figure_5=check_figure5(log))
    for name in ('figure_4', 'figure_5'):
        result[name]['font_sizes_pt'] = roles(name, log)
        result[name]['size_mm'] = log[name]['size_mm']
        assert abs(result[name]['svg_size_mm'][0] - WIDTH_MM) < .1
        assert abs(result[name]['svg_size_mm'][1] - log[name]['size_mm'][1]) < .1
        result[name]['word'] = print_scale(name, log)
        result[name]['png_sha256'] = sha(OUT / f'{name}.png')
        assert result[name]['png_sha256'] == log[name]['png_sha256']
        if folder:
            folder.mkdir(parents=True, exist_ok=True)
            renders(name, result[name]['word'], folder)
    sources = json.loads((OUT / 'sources.json').read_text())
    for item in sources['images']:
        assert sha(ROOT / item['exported']) == item['sha256'], item['label']
    result['copied_unchanged'] = [i['label'] for i in sources['images'] if not i['changed']]
    result['sources_newest_mtime'] = untouched()
    (HERE / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k.startswith('figure')}, indent=1))


if __name__ == '__main__':
    main()
