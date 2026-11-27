# Current extended supplementary materials

This directory corresponds to the 2026-11-27 manuscript **A Mean–Variance Evaluation Framework for Herb Addition: Conditions and Exploratory Application to Published Data**. Numbering below follows that manuscript. Dated module names retain their original names so imports and provenance remain traceable.

| Manuscript item | Data / results | Calculation or drawing source |
|---|---|---|
| Figure 2 and Appendix A: variance conditions | `results/final/261030_figure2_conditions/` | `code/scripts/261030_figure2_conditions/`, `261112_figure2_three_panels/`, `261126_figure_A1_two_panels/` |
| Figure 3 and Appendix B.1: opposite contribution and changed sensitivity | `results/final/261028_three_herbal_models/` | `code/scripts/261028_three_herbal_models/`, `261029_case_figures/` |
| Figure 4a–c and Figure 5a–b: absorption regulation and candidate choice | `results/final/261031_beta_ablation/`, `261124_figure4_reference_draft/` | `code/scripts/261029_multilayer_candidates/`, `261031_beta_ablation/` |
| Appendix B.3: 3,762 sensitivity settings | `results/final/261112_model_assumptions/` | `code/scripts/261112_model_assumptions/` |
| Figure 4d–j and Table C1: seven animal experiments | [303-row table](results/final/261127_seven_experiments_supp/all_comparisons.csv), [91-endpoint direction record](results/final/261127_seven_experiments_supp/endpoint_direction_check.csv) | `code/scripts/261127_figure4_seven_experiments/` |
| Figure 5c–f and Tables C2–C3: Compound Xueshuantong capsule | `results/final/261001c_herb_pair_analysis/transcribed/`, `261025_cxc_mean_variance/` | `code/scripts/261025_cxc_mean_variance/`, `261126b_merged_figures/` |

The complete comparison tables, model grids and sensitivity results extend the summaries printed in the manuscript. [Dataset sources](docs/source_publications.md) and the [data dictionary](docs/DATA_DICTIONARY.md) describe the supplied numerical records. Detailed supplementary derivations and methods from the earlier package are available in the [archive guide](../archive/README.md); their original figure numbering is retained, while the table above gives the current correspondence.

## Numerical reproduction

Follow [reproduction/README.md](reproduction/README.md). The current directory preserves the original relative directory structure (`code/scripts/`, `results/final/`, `results/runs/`) required by the analysis functions. `results/runs/` contains extracted numerical inputs and table-audit records used to generate the seven-experiment table. It does not contain full-text papers.

The source `source_text` fields and line numbers identify the original local text extraction used during the audit; those full-text files are not part of this repository. Use the publication title and source table in the references and row records to locate the published material. The 263-row file under `261112_fig6_cnki_supp/` is an intermediate input retained for the 303-row generator's consistency check. The current study summary uses the 303-row table.

Original module READMEs describe their development-time entry points and figure numbering. For execution from this public repository, use the commands in `reproduction/README.md`; they supply the packaged inputs and keep regenerated outputs separate.
