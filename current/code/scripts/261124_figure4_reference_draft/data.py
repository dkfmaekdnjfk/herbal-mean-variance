"""Load complete existing tables; expose declared Figure 7 comparisons."""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/final/261124_figure4_reference_draft"
SOURCE = ROOT / "results/final/261031_beta_ablation"
SIZE_MM = (183, 285)
ALPHAS = (0., .25, .5, .75)
MARKERS = {0.: "D", .25: "o", .5: "s", .75: "^"}


def read(path):
    with path.open() as stream:
        return [dict(row, source_row=i) for i, row in enumerate(csv.DictReader(stream), 2)]


def numeric(row, name):
    return float(row[name])


def load():
    all_moments = read(SOURCE / "moments.csv")
    all_contrasts = read(SOURCE / "beta_contrasts.csv")
    all_choices = read(SOURCE / "choice_intervals.csv")
    assert [len(r) for r in (all_moments, all_contrasts, all_choices)] == [12312, 2052, 8771]
    moments = [r for r in all_moments if numeric(r, "rho") == 1.]
    contrasts = [r for r in all_contrasts if numeric(r, "rho") == 1.]
    choices = [r for r in all_choices if numeric(r, "rho") == 1. and
               numeric(r, "alpha") in (.25, .5) and numeric(r, "q") in (.05, .28)
               and r["response"] == "K3"]
    assert len(choices) == 21
    return {"moments": moments, "contrasts": contrasts, "choices": choices,
            "loaded_rows": [len(all_moments), len(all_contrasts), len(all_choices)]}


def curve(data, alpha, beta=.8, response="K3", candidate="regulator"):
    rows = [r for r in data["moments"] if numeric(r, "alpha") == alpha
            and numeric(r, "beta_max") == beta and r["candidate"] == candidate
            and r["response"] == response]
    rows.sort(key=lambda r: numeric(r, "q"))
    assert len(rows) == 57
    return rows


def contrast(data, alpha):
    rows = [r for r in data["contrasts"] if numeric(r, "alpha") == alpha
            and r["response"] == "K3"]
    rows.sort(key=lambda r: numeric(r, "q"))
    assert len(rows) == 57
    return rows


def intervals(data, alpha, q, beta):
    rows = [r for r in data["choices"] if numeric(r, "alpha") == alpha
            and numeric(r, "q") == q and numeric(r, "beta_max") == beta]
    rows.sort(key=lambda r: numeric(r, "lambda_lo"))
    return rows


def write_plot_data(data):
    rows = []
    def add(panel, source, row, x, y, beta, display_row=""):
        rows.append({"panel": panel, "source_file": source, "source_row": row["source_row"],
                     "alpha": row["alpha"], "beta_max": beta, "q": row["q"],
                     "response": row["response"], "x": x, "y": y,
                     "display_row": display_row})
    for alpha in ALPHAS:
        for r in curve(data, alpha):
            add("b", "moments.csv", r, r["mean"], r["ratio"], .8)
    for alpha in (.25, .5):
        for r in contrast(data, alpha):
            add("c", "beta_contrasts.csv", r, r["q"],
                1000 * numeric(r, "delta_mean_beta"), "0.8-0")
        for beta in (0., .8):
            for response, panel in (("K3", "d"), ("input", "e")):
                for r in curve(data, alpha, beta, response):
                    add(panel, "moments.csv", r, r["q"], r["ratio"], beta)
    row_id = 0
    for alpha in (.25, .5):
        for q in (.05, .28):
            for beta in (0., .8):
                for r in intervals(data, alpha, q, beta):
                    add("f", "choice_intervals.csv", r, r["lambda_lo"],
                        r["lambda_hi"], beta, row_id)
                row_id += 1
    with (OUT / "plot_data.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def preserved():
    initial = json.loads((OUT / "preserved_sources.json").read_text())
    for name, digest in initial.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    return initial
