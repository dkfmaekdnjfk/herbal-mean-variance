"""Finite observed-dose contrasts; no interpolated responses or invented replicates."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import re
import subprocess

import numpy as np
import scipy
from scipy.stats import t, ttest_ind_from_stats

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "obsidian/99_Assets/papers/261020_independent_pair_tables/Chen2022_BerberineEvodiamine.pdf"
OUT = ROOT / "results/final/261020_berberine_evodiamine"
DOSES = [[0, 0], [30, 0], [0, 0.8], [30, 0.8]]
WEIGHTS = {
    "berberine_increase_evodiamine_zero": [-1, 1, 0, 0],
    "berberine_increase_evodiamine_high": [0, 0, -1, 1],
    "evodiamine_increase_berberine_zero": [-1, 0, 1, 0],
    "evodiamine_increase_berberine_high": [0, -1, 0, 1],
    "berberine_up_evodiamine_down": [0, 1, -1, 0],
    "both_increase": [-1, 0, 0, 1],
    "sum_of_separate_changes_from_evodiamine_only": [1, 0, -2, 1],
    "interaction": [1, -1, -1, 1],
}


def source_tables():
    """Read explicit printed table numbers, never graph positions or colours."""
    endpoints = []
    for page, numbers in [(4, [2, 3]), (5, [4, 5]), (6, [6, 7])]:
        raw = subprocess.check_output(
            ["pdftotext", "-f", str(page), "-l", str(page), "-raw", str(SOURCE), "-"],
            text=True,
        )
        for number in numbers:
            start = re.search(rf"\n表\s*{number}\s", raw).end()
            block = re.split(r"\n(?:表|图)\s*\d", raw[start:], maxsplit=1)[0]
            # Superscript significance markers are joined to the SD in PDF text.
            block = re.sub(r"(?<=\d)[12]）", "", block)
            block = re.sub(r"(?<=\d) (?=\d)", "", block)
            pairs = re.findall(r"(\d+(?:\.\d+)?)±(\d+(?:\.\d+)?)", block)
            assert len(pairs) == (8 if number < 6 else 16), (number, pairs)
            if number < 6:
                names = ["HCT116", "RKO"]
                endpoint = {2: "cell_viability", 3: "wound_closure", 4: "migration_count", 5: "invasion_count"}[number]
                unit = "%" if number < 4 else "cells"
            else:
                names = ["PI3K", "Akt", "E-cadherin", "N-cadherin"]
                endpoint, unit = "protein_expression", "ratio_to_beta_actin"
            for column, name in enumerate(names):
                cells = pairs[4 * column:4 * column + 4]
                endpoints.append(dict(
                    table=number, pdf_page=page, printed_page=97 + page,
                    cell_line=name if number < 6 else ("HCT116" if number == 6 else "RKO"),
                    endpoint=endpoint if number < 6 else name + "_expression", unit=unit,
                    primary=(number == 2), n=3,
                    replicate_structure=("three_observed_fields_not_established_biological_repeats" if number in [3, 4, 5]
                                         else "not_resolved_from_published_methods"),
                    means=[float(m) for m, s in cells], sds=[float(s) for m, s in cells],
                    printed_cells=[m + " ± " + s for m, s in cells],
                    mean_rounding_half=[0.5 * 10 ** (-len(m.partition('.')[2])) for m, s in cells],
                ))
    assert len(endpoints) == 16
    return endpoints


def contrast(means, sds, n, weights, family):
    """Independent-group Welch-Satterthwaite approximation, conditional on n."""
    w, m, s = map(np.asarray, [weights, means, sds])
    parts = w ** 2 * s ** 2 / n
    variance = float(parts.sum())
    df = variance ** 2 / float(np.sum(parts ** 2 / (n - 1)))
    estimate, se = float(w @ m), math.sqrt(variance)
    half = float(t.ppf(.975, df)) * se
    wide = float(t.ppf(1 - .05 / (2 * family), df)) * se
    component_se = np.abs(w) * s / math.sqrt(n)
    return dict(estimate=estimate, se=se, df=df,
                ci95=[estimate - half, estimate + half],
                bonferroni_family=family, bonferroni_ci95=[estimate - wide, estimate + wide],
                se_psd_bounds=[max(0., float(2 * max(component_se) - sum(component_se))), float(sum(component_se))])


def analyze(endpoints):
    rows, dependence = [], []
    checks = 0
    for e in endpoints:
        m = np.array(e["means"])
        sd = np.array(e["sds"])
        answers = {}
        for key, weights in WEIGHTS.items():
            family = 16 if e["primary"] else 112
            ans = contrast(m, sd, e["n"], weights, family)
            ans["mean_rounding_bound"] = float(np.abs(weights) @ e["mean_rounding_half"])
            ans.update(table=e["table"], cell_line=e["cell_line"], endpoint=e["endpoint"],
                       unit=("percentage_points" if e["unit"] == "%" else e["unit"]),
                       comparison=key, weights=weights, primary=e["primary"])
            rows.append(ans)
            answers[key] = ans["estimate"]
            active = np.flatnonzero(weights)
            if len(active) == 2 and set(np.array(weights)[active]) == {-1, 1}:
                a, b = active
                independent = ttest_ind_from_stats(m[a], sd[a], e["n"], m[b], sd[b], e["n"], equal_var=False)
                own_p = 2 * t.sf(abs(ans["estimate"] / ans["se"]), ans["df"])
                assert np.isclose(own_p, independent.pvalue, rtol=1e-12, atol=1e-12)
                checks += 1
            for rho in [-1 / 3, 0, .5, 1.]:
                corr = np.full((4, 4), rho)
                np.fill_diagonal(corr, 1.)
                assert np.linalg.eigvalsh(corr).min() > -1e-12
                cov = corr * np.outer(sd, sd) / e["n"]
                v = float(np.array(weights) @ cov @ np.array(weights))
                dependence.append(dict(table=e["table"], cell_line=e["cell_line"],
                                       endpoint=e["endpoint"], comparison=key, assumed_rho=rho,
                                       se=math.sqrt(max(0., v))))
        # The two sequential decompositions use different backgrounds, not independent evidence.
        joint = answers["berberine_up_evodiamine_down"]
        assert np.isclose(joint, answers["berberine_increase_evodiamine_zero"] - answers["evodiamine_increase_berberine_zero"])
        assert np.isclose(joint, answers["berberine_increase_evodiamine_high"] - answers["evodiamine_increase_berberine_high"])
        assert np.isclose(joint, answers["sum_of_separate_changes_from_evodiamine_only"] - answers["interaction"])
    return rows, dependence, checks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, default=OUT)
    args = p.parse_args()
    if args.output.exists():
        raise SystemExit("Output exists; choose a new --output directory.")
    data = source_tables()
    rows, sensitivity, checks = analyze(data)
    # A separately read Table 2 transcription pins both cell-line mappings.
    assert data[0]["means"] == [100., 83.5, 86.22, 56.04]
    assert data[0]["sds"] == [2.36, 1.85, 6.32, 9.91]
    assert data[1]["means"] == [100., 97.21, 96.21, 65.18]
    assert data[1]["sds"] == [4.75, 5.77, .51, 4.34]
    args.output.mkdir(parents=True)
    products = {"published_measurements.json": dict(dose_order_micromolar=DOSES, endpoints=data),
                "contrasts.json": rows, "dependence_sensitivity.json": sensitivity,
                "analysis_metadata.json": dict(
                    source=str(SOURCE.relative_to(ROOT)), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                    source_doi="10.13422/j.cnki.syfjx.20221529", scipy=scipy.__version__, numpy=np.__version__,
                    table_cells=64, printed_mean_sd_numbers=128, endpoints=16, contrasts=len(rows),
                    primary_contrasts=16, secondary_contrasts=112,
                    two_group_checks_against_scipy=checks, identity_checks=48,
                    note="Summary statistics only. Conditional independent-group intervals; no measured covariance or equivalence margin.",
                )}
    for filename, values in products.items():
        (args.output / filename).write_text(json.dumps(values, ensure_ascii=False, indent=2) + "\n")
    for row in rows:
        if row["primary"]:
            print(row["cell_line"], row["comparison"], f'{row["estimate"]:.2f}',
                  "95% CI", ", ".join(f"{x:.2f}" for x in row["ci95"]))
    print(f"Source cells: 64; contrasts: {len(rows)}; independent SciPy checks: {checks}")


if __name__ == "__main__":
    main()
