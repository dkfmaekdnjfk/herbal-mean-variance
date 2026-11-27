"""Paired beta_max removal: full grid, all outcomes, and candidate choices."""
import json
import time

import numpy as np

from shared import (ALPHAS, BETAS, OUT, POWER, Q, REP_Q, REPEAT_SEEDS,
                    RESPONSES, RHOS, SEED, TOL, compare_envelopes, config,
                    envelope, model, original, settings, source_hashes, write_csv)


def run_grid(seed, power, q_values, save_layers=False):
    points = original.sobol(power, seed)
    moments, paired, choices, changes, layers = [], [], [], [], []
    for rho in RHOS:
        baseline = model.evaluate(points, config(0., rho, 0., .8), "A")
        for q_value in q_values:
            q = float(q_value)
            direct = model.evaluate(points, config(0., rho, q, .8), "effect")
            direct_stats = {r["response"]: r
                            for r in original.statistics(direct, baseline)}
            for alpha in ALPHAS:
                outputs = {beta: model.evaluate(points, config(alpha, rho, q, beta),
                                                "regulator") for beta in BETAS}
                # beta affects A uptake only; every upstream realization is identical.
                for key in ("ca", "cb", "rb", "eadded"):
                    assert np.array_equal(outputs[0.][key], outputs[.8][key]), key
                if rho == 0.:
                    assert np.array_equal(outputs[0.]["f"], outputs[.8]["f"])
                if alpha == 0.:
                    assert np.array_equal(outputs[0.]["f"], baseline["f"])
                candidate_stats, envelopes = {}, {}
                meta = {"seed": seed, "power": power, "alpha": alpha,
                        "rho": rho, "q": q}
                for beta in BETAS:
                    rows = original.statistics(outputs[beta], baseline)
                    candidate_stats[beta] = {r["response"]: r for r in rows}
                    for row in rows:
                        response = row["response"]
                        reference = direct_stats[response]
                        stats = {
                            "A": (reference["mean_a"], reference["var_a"]),
                            "effect": (reference["mean"], reference["var"]),
                            "regulator": (row["mean"], row["var"]),
                        }
                        for name, (mu, var) in stats.items():
                            moments.append({
                                **meta, "beta_max": beta, "candidate": name,
                                "response": response, "mean": mu, "var": var,
                                "mean_a": row["mean_a"], "var_a": row["var_a"],
                                "delta_mean": mu - row["mean_a"],
                                "delta_var": var - row["var_a"],
                                "ratio": var / row["var_a"],
                                "mean_maintained": int(mu - row["mean_a"] >= -TOL),
                                "variance_reduced": int(var < row["var_a"] - TOL),
                            })
                        env = envelope(stats)
                        envelopes[(beta, response)] = env
                        choices.extend({**meta, "beta_max": beta, "response": response,
                                        **item} for item in env)
                for contrast in original.statistics(outputs[.8], outputs[0.]):
                    response = contrast["response"]
                    off = candidate_stats[0.][response]
                    on = candidate_stats[.8][response]
                    joint_off = off["mean_maintained"] and off["variance_reduced"]
                    joint_on = on["mean_maintained"] and on["variance_reduced"]
                    paired.append({
                        **meta, "response": response, "mean_a": on["mean_a"],
                        "var_a": on["var_a"], "mean_off": off["mean"],
                        "mean_on": on["mean"], "var_off": off["var"],
                        "var_on": on["var"], "ratio_off_a": off["ratio"],
                        "ratio_on_a": on["ratio"], "delta_mean_beta": contrast["delta_mean"],
                        "delta_var_beta": contrast["delta_var"],
                        "ratio_on_off": contrast["ratio"],
                        "var_beta_change": contrast["var_delta"],
                        "cov_off_beta_change": contrast["cov_a_delta"],
                        "identity_error": contrast["identity_error"],
                        "joint_off": int(joint_off), "joint_on": int(joint_on),
                    })
                    changes.extend({
                        **meta, "response": response, **item,
                    } for item in compare_envelopes(envelopes[(0., response)],
                                                    envelopes[(.8, response)]))
                if save_layers and any(abs(q - v) < 1e-10 for v in REP_Q):
                    for beta in BETAS:
                        for name, output in (("A", baseline), ("effect", direct),
                                             ("regulator", outputs[beta])):
                            for stage in ("ca", "ra", "ea", "t1", "t2", "signal", "f"):
                                mu, var = original.moments(output[stage])
                                ma, va = original.moments(baseline[stage])
                                layers.append({**meta, "beta_max": beta,
                                               "candidate": name, "stage": stage,
                                               "mean": mu, "var": var,
                                               "mean_a": ma, "var_a": va,
                                               "ratio": var / va})
        print(f"Completed seed={seed} rho={rho}", flush=True)
    return moments, paired, choices, changes, layers


def main():
    started = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    specification = settings()
    # This file precedes the first simulation; the design is not chosen from outcomes.
    (OUT / "settings.json").write_text(json.dumps(specification, ensure_ascii=False, indent=2))
    products = run_grid(SEED, POWER, Q, save_layers=True)
    names = ("moments.csv", "beta_contrasts.csv", "choice_intervals.csv",
             "choice_changes.csv", "layer_moments.csv")
    for name, rows in zip(names, products):
        write_csv(name, rows)
    repeats = [run_grid(seed, 17, REP_Q) for seed in REPEAT_SEEDS]
    for index, name in ((1, "repeat_contrasts.csv"), (2, "repeat_choices.csv")):
        write_csv(name, [row for product in repeats for row in product[index]])
    assert specification["source_hashes"] == source_hashes()
    (OUT / "run_manifest.json").write_text(json.dumps({
        "elapsed_seconds": time.perf_counter() - started,
        "row_counts": dict(zip(names, map(len, products))),
        "source_hashes_unchanged": True,
    }, indent=2))
    print((OUT / "run_manifest.json").read_text(), flush=True)


if __name__ == "__main__":
    main()
