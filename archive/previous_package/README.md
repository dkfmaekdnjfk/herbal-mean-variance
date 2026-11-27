> Historical analysis record. Figure numbers and manuscript claims below belong to earlier drafts. See the repository root and current/README.md for the current manuscript mapping.

# Efficacy and Stability of Herbal Combinations — Public Supplementary Repository

This repository hosts the extended supplementary documentation, derived analysis tables, auxiliary figures, and reproduction code accompanying the Master's thesis **"Efficacy and Stability of Herbal Combinations"** (Gachon University).

The printed thesis has three appendices: Appendix A (derivations, `Figure A1`), Appendix B (equations of the hypothetical models, `Table B1–B2`) and Appendix C (published values and multiplicity-adjusted intervals, `Table C1–C4`, `Figure C1`). Sensitivity grids, numerical verification records, auxiliary figures, extracted table datasets, and analysis scripts are archived here.

## Package Summary

- **Total files**: 260 (18.33 MB)
- **Categories**: `docs/` (18 files), `data/` (52 files), `figures/` (12 files), `code/` (178 files)
- **Integrity manifest**: [`MANIFEST.json`](MANIFEST.json) (SHA-256 checksums for every file)

## Directory Map

Folder keys `A0`–`A9` are archive folder names kept from the drafting stage. They are not thesis appendix numbers; the Topic column names the thesis section or figure each folder supports.

| Folder key | Topic | Extended Docs (`docs/`) | Derived Data (`data/`) | Auxiliary Figures (`figures/`) | Reproduction Scripts (`code/`) |
|---|---|---|---|---|---|
| **A.0** | Observation units & variance definitions | `A0_Observation_Units_Variance.md` | — | — | — |
| **A.1** | Mathematical theory & figure conditions | `A1_Theory_MeanVariance.md`, `A1_Methods_Mathematical_Figures.md` | `data/A1/` (connections & checks) | *(Figure A1 in thesis Appendix A)* | `code/A1/261030_theory_conditions/` |
| **A.2** | Two biological relations response model (Figure 3) | `A2_Methods_Biological_Relations_Figure3.md` | `data/A2/` (moments, 24,442-row grid checks) | *(Figure 3 in main text)* | `code/A2/` (3 script folders) |
| **A.3** | Multilayer candidate comparison (Figure 4) | `A3_Methods_Multilayer_Candidates_Figure4.md`, `A3_Supplementary_Multilayer_Figure4.md` | `data/A3/` (beta ablation, multilayer grids, 3,762-setting assumption checks) | `figures/A3/` (4 auxiliary figures, PNG/PDF) | `code/A3/` (4 script folders) |
| **A.4** | Literature search & Table 1 six studies | `A4_Methods_Literature_Search_Selection.md`, `A4_Supplementary_Table1_Six_Studies.md` | `data/A4/` (Niknam 8-comparison table & metadata) | — | `code/A4/261029_niknam_addon_review/` |
| **A.5** | CNKI animal experiments (Figure 4d–j) | `A5_Supplementary_CNKI_Figure6.md` | `data/A5/` (`all_comparisons.csv` 303 rows, `endpoint_direction_check.csv` 91 endpoints) | *(Figure 4d–j in main text)* | `code/A5/261111_cnki_fig6/`, `code/A5/261127_figure4_seven_experiments/` |
| **A.6** | Component concentration & replacement (Sections 3.3.1–3.3.2) | `A6_Methods_Component_Response_Summary.md`, `A6_Supplementary_Methods_Component_Response.md`, `A6_Supplementary_Figure_Component_Response.md` | `data/A6/` (Shi, Chen, Li published summaries & contrasts) | `figures/A6/figure3_supplement.png` & `.pdf` | `code/A6/` (3 script folders) |
| **A.7** | Lianhua Qingwen capsule (LHQWC) batch analysis (Figure 5) | `A7_Supplementary_Methods_LHQWC_Figure5.md`, `A7_Supplementary_Results_LHQWC_Figure5.md`, `A7_Supplementary_LHQWC_820_Batch_Exclusions.md` | `data/A7/` (36 specifications, 820 exclusions, LOO CV, bootstrap, 2,000 split evaluations) | *(Figure 5 in main text)* | `code/A7/` (3 script folders) |
| **A.8** | Compound Xueshuantong capsule (CXC) selection (Figure 7) | `A8_Supplementary_Methods_CXC_Figure7.md`, `A8_Supplementary_Results_CXC_Figure7.md` | `data/A8/` (moments, contrasts, selection intervals & uncertainty) | *(Figure 7 in main text)* | `code/A8/` (2 script folders) |
| **A.9** | Pharmacokinetics & fecal excretion | `A9_Supplementary_Lu2018_Excretion.md` | *(Summary values in thesis Section 3.4.3 & A9 doc)* | `figures/A9/rb1_time.png` & `.pdf` | `code/A9/261029_lu2018_supplement/` |

## Third-Party Source Papers Notice

Original published papers and publisher-owned PDF files are **not redistributed** in this public repository for copyright compliance. Every published table value used in the analyses is cited by DOI in the thesis References (`[1]`–`[29]`) and documented with its exact source table number in `docs/` and `data/`. Some archived scripts in `code/` retain relative provenance strings pointing to local copies of original published papers (`obsidian/99_Assets/...`); those third-party files are omitted by design and can be retrieved directly via their DOIs.

## Data and Code Availability Statement (Thesis Template)

> The values extracted from published tables, the full results and sensitivity analyses of the hypothetical models, the resampling and cross-validation results, and the analysis code are available in the `<REPOSITORY_NAME>` repository, `<PERSISTENT_IDENTIFIER>`. (Thesis Section 2.6.)
