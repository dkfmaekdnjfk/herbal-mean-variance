# Herbal mean–variance: extended supplements and code

Extended supplementary materials for **A Mean–Variance Evaluation Framework for Herb Addition: Conditions and Exploratory Application to Published Data** (Gachon University, manuscript snapshot dated 2026-11-27).

The research asks when adding a herb while retaining the existing herb dose can preserve mean efficacy and reduce final response variance. The repository separates material used in the current manuscript from analyses preserved from earlier drafts.

| Directory | Contents |
|---|---|
| [`current/`](current/README.md) | Complete numerical tables beyond the printed appendix, analysis inputs and results, and runnable reproduction commands. |
| [`archive/`](archive/README.md) | Previous supplementary package: earlier literature comparisons, component replacement, Lianhua Qingwen batch analyses and other historical supporting work. |

Start with the [supplementary data map](current/README.md), [data definitions](current/docs/DATA_DICTIONARY.md), and [reproduction instructions](current/reproduction/README.md). The publication source table includes seven animal experiments, 27 treatment comparisons and 91 endpoints, giving 303 endpoint-level comparisons. The full sensitivity calculation contains 3,762 settings and 11,286 response rows.

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r current/requirements.txt
python current/reproduction/reproduce.py --task all
```

The runner recalculates the documented analyses using the original model and analysis functions. It checks the generated values against the included results and writes new outputs to `current/reproduced/`. It does not overwrite the stored results. See [the verification record](verification/README.md) for the executed checks and environment.

## Cite and trace sources

Use [`CITATION.cff`](CITATION.cff) for this repository. Cite the repository URL and commit identifier for the snapshot used. A version DOI has not yet been issued. Sources of the current datasets are listed in [`current/docs/source_publications.md`](current/docs/source_publications.md); earlier supplementary analyses retain their own citations. Extracted values carry study, table, endpoint and treatment identifiers. The supplied records are published summary statistics and our analysis outputs. The analyses use published treatment-level means, SDs and sample sizes.

[`MANIFEST.json`](MANIFEST.json) records SHA-256 hashes. [`PUBLICATION_MAP.json`](PUBLICATION_MAP.json) links copied files to their original project-relative paths and hashes. [`current/supplementary_snapshot.json`](current/supplementary_snapshot.json) identifies the manuscript version used to assemble this package.
