"""Reuse the active Figure 7 model and its moment/selection calculations."""
from dataclasses import asdict, replace
from pathlib import Path
import csv
import hashlib
import importlib
import json
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "code/scripts/261029_multilayer_candidates"
OUT = ROOT / "results/final/261031_beta_ablation"
sys.path.insert(0, str(SOURCE))
original = importlib.import_module("analyze")
model = importlib.import_module("model")

BASE = replace(original.BASE, s=.19)
ALPHAS = (0., .25, .5, .75)
RHOS = (0., .7, 1.)
BETAS = (0., .8)
Q = original.Q.copy()
RESPONSES = ("input", "K3", "K05")
TOL = original.TOL
POWER = 15
SEED = 261029
REPEAT_SEEDS = (261030, 261031)
REP_Q = (.05, .28)


def config(alpha, rho, q, beta):
    return replace(BASE, uptake_max=alpha, rho=rho, q=q, beta_max=beta)


def write_csv(name, rows):
    if not rows:
        raise ValueError(f"Empty output: {name}")
    with (OUT / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def load_csv(name):
    with (OUT / name).open() as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes():
    paths = [
        SOURCE / "model.py", SOURCE / "analyze.py", SOURCE / "verify.py",
        ROOT / "code/scripts/261029_multilayer_minimal/model.py",
        ROOT / "results/final/261029_multilayer_candidates/controls.csv",
        ROOT / "results/final/261029_multilayer_candidates/settings.json",
    ]
    return {str(p.relative_to(ROOT)): digest(p) for p in paths}


def scenario_key(row):
    return (float(row["alpha"]), float(row["rho"]),
            float(row["q"]), row["response"])


def winning_set(stats, winner):
    """Include curves identical over the whole interval, especially A ties."""
    mu, var = stats[winner]
    return "|".join(sorted(name for name, (m, v) in stats.items()
                           if abs(m - mu) < 1e-13 and abs(v - var) < 1e-13))


def envelope(stats):
    return [{**r, "winners": winning_set(stats, r["winner"])}
            for r in original.utility_intervals(stats)]


def compare_envelopes(off, on):
    """Overlay all open intervals; finite switching boundaries are ties."""
    cuts = sorted({float(r[k]) for group in (off, on) for r in group
                   for k in ("lambda_lo", "lambda_hi")})
    output = []
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        probe = (lo + hi) / 2 if np.isfinite(hi) else max(1., 2 * lo + 1)
        groups = [next(r["winners"] for r in group
                       if r["lambda_lo"] <= probe < r["lambda_hi"])
                  for group in (off, on)]
        item = {"lambda_lo": lo, "lambda_hi": hi,
                "winners_off": groups[0], "winners_on": groups[1],
                "changed": int(groups[0] != groups[1])}
        if output and all(output[-1][k] == item[k] for k in
                          ("winners_off", "winners_on", "changed")):
            output[-1]["lambda_hi"] = hi
        else:
            output.append(item)
    return output


def settings():
    return {
        "base": asdict(BASE), "alpha": ALPHAS, "rho": RHOS,
        "q": Q.tolist(), "beta_max": BETAS, "responses": RESPONSES,
        "qmc_power": POWER, "seed": SEED, "repeat_power": 17,
        "repeat_seeds": REPEAT_SEEDS, "representative_q": REP_Q,
        "tolerance": TOL, "source_hashes": source_hashes(),
        "design": "All factors fixed before running; s=.19 inherited post hoc slice.",
        "q_strata": "57 ordered q values split into three groups of 19.",
        "selection": "Separate A/effect/regulator envelope for each beta; lambda>=0.",
        "tie_policy": "Identical utility curves retained as co-winners; boundaries tie.",
    }
