"""Complete direction/size distributions and exact utility-envelope changes."""
from collections import defaultdict
import json

import numpy as np

from shared import OUT, Q, TOL, load_csv, scenario_key, write_csv


def direction(values):
    a = np.asarray(values)
    return {"decreased": int((a < -TOL).sum()),
            "unchanged": int((abs(a) <= TOL).sum()),
            "increased": int((a > TOL).sum())}


def summary(rows):
    dm = np.array([float(r["delta_mean_beta"]) for r in rows])
    dv = np.array([float(r["delta_var_beta"]) for r in rows])
    ratio = np.array([float(r["ratio_on_off"]) for r in rows])
    off = np.array([int(r["joint_off"]) for r in rows], bool)
    on = np.array([int(r["joint_on"]) for r in rows], bool)
    return {
        "count": len(rows),
        **{f"mean_{key}": value for key, value in direction(dm).items()},
        **{f"variance_{key}": value for key, value in direction(dv).items()},
        "delta_mean_min": float(dm.min()), "delta_mean_median": float(np.median(dm)),
        "delta_mean_max": float(dm.max()),
        "delta_var_min": float(dv.min()), "delta_var_median": float(np.median(dv)),
        "delta_var_max": float(dv.max()),
        "ratio_on_off_min": float(ratio.min()),
        "ratio_on_off_median": float(np.median(ratio)),
        "ratio_on_off_max": float(ratio.max()),
        "joint_both": int((off & on).sum()),
        "joint_on_only": int((~off & on).sum()),
        "joint_off_only": int((off & ~on).sum()),
        "joint_neither": int((~off & ~on).sum()),
    }


def main():
    rows = load_csv("beta_contrasts.csv")
    groups = defaultdict(list)
    stratified = defaultdict(list)
    for row in rows:
        key = (float(row["alpha"]), float(row["rho"]), row["response"])
        groups[key].append(row)
        index = int(np.argmin(abs(Q - float(row["q"]))))
        stratified[(*key, index // 19)].append(row)
    totals = [{"alpha": a, "rho": rho, "response": response, **summary(group)}
              for (a, rho, response), group in groups.items()]
    strata = [{"alpha": a, "rho": rho, "response": response,
               "q_stratum": band, "q_min": min(float(r["q"]) for r in group),
               "q_max": max(float(r["q"]) for r in group), **summary(group)}
              for (a, rho, response, band), group in stratified.items()]
    write_csv("direction_sizes.csv", totals)
    write_csv("q_strata.csv", strata)
    histograms = []
    for (a, rho, response), group in groups.items():
        for metric in ("delta_mean_beta", "delta_var_beta"):
            values = np.array([float(r[metric]) for r in group])
            if np.ptp(values) == 0:
                bins = [(float(values[0]), float(values[0]), len(values))]
            else:
                counts, edges = np.histogram(values, bins=8)
                bins = list(zip(edges[:-1], edges[1:], counts))
            for index, (lo, hi, count) in enumerate(bins):
                histograms.append({
                    "alpha": a, "rho": rho, "response": response, "metric": metric,
                    "bin": index, "lo": lo, "hi": hi, "count": int(count),
                    "right_inclusive": int(index == len(bins) - 1),
                })
    write_csv("delta_histograms.csv", histograms)
    comparisons = defaultdict(list)
    for row in load_csv("choice_changes.csv"):
        comparisons[scenario_key(row)].append(row)
    intervals = defaultdict(lambda: defaultdict(list))
    for row in load_csv("choice_intervals.csv"):
        intervals[scenario_key(row)][float(row["beta_max"])].append(row)
    per_case = []
    for (a, rho, q, response), overlays in comparisons.items():
        key = (a, rho, q, response)
        seq = {}
        for beta in (0., .8):
            seq[beta] = " > ".join(r["winners"] for r in intervals[key][beta])
        per_case.append({
            "alpha": a, "rho": rho, "q": q, "response": response,
            "any_lambda_changed": int(any(int(r["changed"]) for r in overlays)),
            "sequence_changed": int(seq[0.] != seq[.8]),
            "sequence_off": seq[0.], "sequence_on": seq[.8],
        })
    write_csv("choice_case_summary.csv", per_case)
    choices = defaultdict(list)
    for r in per_case:
        choices[(r["alpha"], r["rho"], r["response"])].append(r)
    write_csv("choice_summary.csv", [{
        "alpha": a, "rho": rho, "response": response, "count": len(group),
        "any_lambda_changed": sum(r["any_lambda_changed"] for r in group),
        "sequence_changed": sum(r["sequence_changed"] for r in group),
    } for (a, rho, response), group in choices.items()])
    representatives = [
        r for r in rows if float(r["rho"]) == 1. and
        any(abs(float(r["q"]) - q) < 1e-10 for q in (.05, .28))
    ]
    write_csv("representatives.csv", representatives)
    print(json.dumps(totals, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
