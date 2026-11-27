"""Read published summaries and previously calculated contrasts for Figure 3."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[3]


def load_inputs():
    shi = json.loads((ROOT / 'results/final/261020_shi2013/published_table.json').read_text())
    chen = json.loads((ROOT / 'results/final/261020_berberine_evodiamine/published_measurements.json').read_text())
    contrasts = json.loads((ROOT / 'results/final/261020_berberine_evodiamine/contrasts.json').read_text())
    with (ROOT / 'results/final/261018_danshen_exchange/replay/derived/input_19_full.csv').open() as f:
        li = {int(r['No']): r for r in csv.DictReader(f)}
    with (ROOT / 'results/final/261018_danshen_exchange/derived/matched_background_exchange_contrasts.csv').open() as f:
        li_contrasts = list(csv.DictReader(f))
    return shi, chen, contrasts, li, li_contrasts


def unique(records, **keys):
    selected = [r for r in records if all(r.get(k) == v for k, v in keys.items())]
    if len(selected) != 1:
        raise ValueError(f'Expected one match, got {len(selected)} for {keys}')
    return selected[0]
