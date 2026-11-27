"""Verify preservation, mechanism-null cases, choices, and independent integrals."""
from collections import defaultdict
import csv
import importlib
import json
import math
from pathlib import Path
import sys

import numpy as np
import scipy

from shared import (ALPHAS, OUT, Q, REP_Q, RESPONSES, RHOS, SOURCE,
                    config, digest, load_csv, model, original, scenario_key,
                    source_hashes)


def stats_index(moments):
    groups = defaultdict(dict)
    for r in moments:
        groups[(*scenario_key(r), float(r["beta_max"]))][r["candidate"]] = (
            float(r["mean"]), float(r["var"]))
    return groups


def check_envelopes(groups):
    envelopes = defaultdict(list)
    for r in load_csv("choice_intervals.csv"):
        key = (*scenario_key(r), float(r["beta_max"]))
        envelopes[key].append(r)
        stats = groups[key]
        lo, hi = float(r["lambda_lo"]), float(r["lambda_hi"])
        for point in [lo, hi] if math.isfinite(hi) else [lo]:
            scores = {n: m - point * v for n, (m, v) in stats.items()}
            best = max(scores.values())
            for winner in r["winners"].split("|"):
                assert scores[winner] >= best - 1e-10 * max(1., abs(best))
        if math.isinf(hi):
            assert stats[r["winner"]][1] <= min(v for _, v in stats.values()) + 1e-13
    for group in envelopes.values():
        assert float(group[0]["lambda_lo"]) == 0.
        assert math.isinf(float(group[-1]["lambda_hi"]))
        for left, right in zip(group[:-1], group[1:]):
            assert left["lambda_hi"] == right["lambda_lo"]
    overlays = defaultdict(list)
    for row in load_csv("choice_changes.csv"):
        key = scenario_key(row)
        overlays[key].append(row)
        lo, hi = float(row["lambda_lo"]), float(row["lambda_hi"])
        point = (lo + hi) / 2 if math.isfinite(hi) else max(1., 2 * lo + 1)
        for beta, field in ((0., "winners_off"), (.8, "winners_on")):
            stats = groups[(*key, beta)]
            scores = {n: m - point * v for n, (m, v) in stats.items()}
            best = max(scores.values())
            assert all(scores[n] >= best - 1e-10 * max(1., abs(best))
                       for n in row[field].split("|"))
        assert int(row["changed"]) == (row["winners_off"] != row["winners_on"])
    for group in overlays.values():
        assert float(group[0]["lambda_lo"]) == 0.
        assert math.isinf(float(group[-1]["lambda_hi"]))
        assert all(a["lambda_hi"] == b["lambda_lo"]
                   for a, b in zip(group[:-1], group[1:]))
    return {"envelopes": len(envelopes), "overlaid_scenarios": len(overlays)}


def main():
    specification = json.loads((OUT / "settings.json").read_text())
    assert specification["source_hashes"] == source_hashes()
    rows = load_csv("moments.csv")
    assert len(rows) == 12312
    keys = [(*scenario_key(r), r["beta_max"], r["candidate"]) for r in rows]
    assert len(set(keys)) == len(rows)
    groups = stats_index(rows)
    assert len(groups) == 4104
    for key, stats in groups.items():
        alpha, rho, q, response, beta = key
        for candidate in ("A", "effect"):
            assert stats[candidate] == groups[(*key[:-1], .8 - beta)][candidate]
        if beta == 0. and alpha == 0.:
            assert stats["A"] == stats["regulator"]
        if rho == 0.:
            assert stats["regulator"] == groups[(*key[:-1], .8 - beta)]["regulator"]
    old = {}
    with (SOURCE.parents[2] / "results/final/261029_multilayer_candidates/controls.csv").open() as f:
        for row in csv.DictReader(f):
            key = (float(row["uptake_max"]), float(row["rho"]), float(row["q"]),
                   row["response"], row["candidate"])
            old[key] = row
    maximum_old_error = 0.
    checked = 0
    for row in rows:
        if float(row["beta_max"]) != .8 or row["candidate"] == "A":
            continue
        key = (*scenario_key(row), row["candidate"])
        previous = old[key]
        for field in ("mean", "var", "delta_mean", "delta_var", "ratio"):
            maximum_old_error = max(maximum_old_error,
                                    abs(float(row[field]) - float(previous[field])))
        checked += 1
    assert checked == len(old) == 4104
    assert maximum_old_error < 1e-12
    contrasts = load_csv("beta_contrasts.csv")
    assert len(contrasts) == 2052
    maximum_identity_error = 0.
    for row in contrasts:
        muoff, muon, voff, von = (float(row[k]) for k in
                                  ("mean_off", "mean_on", "var_off", "var_on"))
        assert abs(float(row["delta_mean_beta"]) - (muon - muoff)) < 1e-14
        assert abs(float(row["delta_var_beta"]) - (von - voff)) < 1e-14
        assert abs(float(row["ratio_on_off"]) - von / voff) < 1e-13
        e = von - voff - float(row["var_beta_change"]) - 2 * float(row["cov_off_beta_change"])
        maximum_identity_error = max(maximum_identity_error, abs(e))
    assert maximum_identity_error < 1e-13
    selection = check_envelopes(groups)
    repeats = load_csv("repeat_contrasts.csv")
    primary = {scenario_key(r): r for r in contrasts}
    repeat_error = defaultdict(float)
    for row in repeats:
        ref = primary[scenario_key(row)]
        for field in ("mean_off", "mean_on", "var_off", "var_on",
                      "delta_mean_beta", "delta_var_beta"):
            repeat_error[field] = max(repeat_error[field],
                                      abs(float(row[field]) - float(ref[field])))
    assert len(repeats) == 144
    assert max(repeat_error.values()) < 2e-5
    primary_choices, repeat_choices = defaultdict(list), defaultdict(list)
    for row in load_csv("choice_intervals.csv"):
        primary_choices[(*scenario_key(row), float(row["beta_max"]))].append(row)
    for row in load_csv("repeat_choices.csv"):
        key = (int(row["seed"]), *scenario_key(row), float(row["beta_max"]))
        repeat_choices[key].append(row)
    switch_errors = []
    for key, repeated in repeat_choices.items():
        reference = primary_choices[key[1:]]
        assert [r["winners"] for r in reference] == [r["winners"] for r in repeated]
        for a, b in zip(reference, repeated):
            if math.isfinite(float(a["lambda_hi"])):
                switch_errors.append(abs(float(b["lambda_hi"]) / float(a["lambda_hi"]) - 1))
    assert len(repeat_choices) == 288
    histograms = defaultdict(int)
    for row in load_csv("delta_histograms.csv"):
        key = (float(row["alpha"]), float(row["rho"]), row["response"], row["metric"])
        histograms[key] += int(row["count"])
    assert len(histograms) == 72 and all(n == 57 for n in histograms.values())
    # Reuse the old independent tensor integration, not another Sobol implementation.
    previous_verify = importlib.import_module("verify")
    quadrature = []
    for alpha in (.25, .5):
        for q in REP_Q:
            for beta in (0., .8):
                cfg = config(alpha, 1., q, beta)
                fourth = previous_verify.quadrature(cfg, "regulator", 4)
                fifth = previous_verify.quadrature(cfg, "regulator", 5)
                ref = primary[(alpha, 1., q, "K3")]
                suffix = "off" if beta == 0. else "on"
                target = np.array([float(ref[f"mean_{suffix}"]),
                                   float(ref[f"var_{suffix}"])])
                convergence = float(max(abs(fifth - fourth)))
                error = float(max(abs(fifth[:2] - target)))
                assert convergence < 2e-5 and error < 2e-5
                quadrature.append({"alpha": alpha, "q": q, "beta_max": beta,
                                   "order4": fourth.tolist(), "order5": fifth.tolist(),
                                   "max_order_change": convergence,
                                   "max_qmc_error_mean_variance": error})
    # Explicitly test that only A uptake changes at identical upstream realizations.
    points = original.sobol(12, 261031)
    null_count = 0
    uptake_identity_error = 0.
    for alpha in ALPHAS:
        for rho in RHOS:
            for q in REP_Q:
                off, on = [model.evaluate(points, config(alpha, rho, q, beta), "regulator")
                           for beta in (0., .8)]
                for field in ("ca", "cb", "rb", "eadded"):
                    assert np.array_equal(off[field], on[field])
                test_cfg = config(alpha, rho, q, .8)
                p = off["eadded"] / (test_cfg.reg_half + off["eadded"])
                expected_change = (-model.minimal.P.r0 * test_cfg.s * rho
                                   * test_cfg.beta_max * p * (1 - alpha * p) * points[2])
                uptake_identity_error = max(
                    uptake_identity_error,
                    float(max(abs(on["ra"] - off["ra"] - expected_change))))
                assert uptake_identity_error < 1e-14
                for result in (off, on):
                    for field in ("ra", "rb", "f"):
                        assert np.all((result[field] >= 0) & (result[field] <= 1))
                if rho == 0.:
                    assert np.array_equal(off["f"], on["f"])
                    null_count += 1
    assert specification["source_hashes"] == source_hashes()
    checks = {
        "moments_rows": len(rows), "contrast_rows": len(contrasts),
        "unique_scenarios_beta": len(groups),
        "original_rows_reproduced": checked, "max_original_error": maximum_old_error,
        "max_paired_variance_identity_error": maximum_identity_error,
        "unchanged_A_and_effect": True, "rho_zero_exact_null": True,
        "alpha_beta_zero_equals_A": True, "upstream_same_realizations": True,
        "representative_rho_zero_checks": null_count,
        "max_exact_uptake_change_identity_error": uptake_identity_error,
        "selection": selection, "repeat_rows": len(repeats),
        "max_repeat_error": dict(repeat_error), "independent_quadrature": quadrature,
        "repeat_choice_sequences_unchanged": len(repeat_choices),
        "max_relative_switch_shift": max(switch_errors),
        "complete_histograms": len(histograms),
        "source_hashes_unchanged": True,
        "environment": {"python": sys.version, "numpy": np.__version__,
                        "scipy": scipy.__version__},
        "new_code_hashes": {p.name: digest(p) for p in Path(__file__).parent.glob("*.py")},
    }
    (OUT / "verification.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2))
    print(json.dumps(checks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
