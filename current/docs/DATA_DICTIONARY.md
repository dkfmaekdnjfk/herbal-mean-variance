# Data definitions and sources

## Animal experiments

`results/final/261127_seven_experiments_supp/all_comparisons.csv` has one row per A-versus-A+B endpoint comparison (303 rows across seven experiments). Several rows share the same animals or A+B treatment. Rows are not independent experiments.

| Fields | Meaning |
|---|---|
| `comparison_id`, `panel` | Current Figure 4d–j identifiers. |
| `comparison_id_261112` | Identifier in the earlier six-experiment table, where applicable. |
| `experiment`, `table`, `endpoint_printed`, `endpoint`, `unit` | Study and published table, original endpoint label, English label and response unit. |
| `group_A`, `group_AB`, `A_dose`, `AB_dose`, `dose_unit`, `B_added` | Treatment definitions and doses. |
| `mean_A`, `sd_A`, `n_A`, `mean_AB`, `sd_AB`, `n_AB` | Published treatment summary statistics. SD is standard deviation; these are not individual-animal data. |
| `mean_normal`, `mean_model` and corresponding SD/n fields | Normal and disease-model reference summaries. |
| `variance_ratio_R` | `(sd_AB / sd_A)^2`, without the small-sample correction used by historical log-ratio fields. |
| `x_shift_over_gap` | `(mean_AB - mean_A) / (mean_normal - mean_model)`. |
| `x_improvement`, `x_direction_source` | Plotted improvement direction. Two Shenqi serum alkaline-phosphatase rows follow the author's stated increasing direction instead of the normal-model gap. |
| `grey_region` | 1 when `x_improvement > 0` and `variance_ratio_R < 1`. This is a descriptive region. |
| `source_text`, `line_*` | Provenance of the local extraction used for transcription; full-text files themselves are not distributed. |
| `n_*`, `flag_*`, `*_note` audit fields | Published sample sizes, rounding checks and source-interpretation records. |

The separate `endpoint_direction_check.csv` documents all 91 endpoint directions and source passages. Transcription CSVs and the original table generator are included under `results/runs/` and `code/scripts/`.

## Hypothetical models

Model parameters are dimensionless and specified in the calculation modules and parameter tables linked from the [supplementary data map](../README.md). `alpha` is the additional uptake ceiling; `beta_max` is the shared-absorption dampening ceiling; `q` controls added-herb manufacturing variation; `rho` controls shared absorption. `candidate` distinguishes A, direct-effect addition and regulating addition. `response` is the pre-saturation input, output at K=3, or output at K=0.5. `mean`, `var`, `mean_a`, `var_a` refer to integration over the specified condition distribution. `ratio` is final variance divided by A variance. `variant` identifies the changed assumption in the sensitivity grid. All settings and seeds are stored with the results.

## Compound Xueshuantong capsule

`cxc_outcomes_all.csv` contains 143 published summary rows (13 treatments × 11 endpoints), including reference treatments. `moments.csv` contains the nine candidate formulations S1–S9 × 11 endpoints (99 rows). Fields `mean`, `sd`, `n`, `unit` and `cell_printed` retain the published summaries. `variance` is SD squared. `direction` sets the beneficial direction; `benefit` is the signed mean difference from the disease model. `selection_intervals.csv` gives the lambda ranges maximizing benefit minus lambda times variance. `selection_uncertainty.csv` reports plug-in normal-sampling frequencies using the stored means/SDs, 50,000 draws and seed 261025.

Source: Liu et al., PLOS ONE (2014), DOI [10.1371/journal.pone.0112675](https://doi.org/10.1371/journal.pone.0112675), Table 1 and Table S1. Other current dataset sources are listed in [source_publications.md](source_publications.md).
