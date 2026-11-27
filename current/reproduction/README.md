# Numerical reproduction

From the repository root, install `current/requirements.txt` and run:

```bash
python current/reproduction/reproduce.py --task all
```

Each task can also be run separately with `--task theory`, `--task beta`, `--task sensitivity`, `--task cnki`, or `--task cxc`.

| Task | What is recomputed and compared |
|---|---|
| `theory` | Figure 2 affine cases; original Figure 3 grid checks, quadrature examples and exact input-variance boundary. |
| `beta` | Original full alpha/rho/q/beta grid, using the original Sobol points and seed: moments, beta contrasts, candidate choice intervals, choice changes and stage moments. |
| `sensitivity` | All 3,762 settings, each evaluated for three responses; all 11,286 moment rows are compared with saved values. |
| `cnki` | Original 303-row generator from numerical transcription tables; byte comparison of both the comparison table and 91-endpoint direction record; arithmetic checks and direction-based counts. |
| `cxc` | All 143 published summary rows feed the original analysis functions; 99 formulation-outcome moment rows, all choice intervals and pairwise choices, 50,000-draw selection frequencies and contrasts are compared with saved tables. |

`reproduce_models.py` and `reproduce_literature.py` orchestrate the original functions; model equations and statistical calculations are imported from `code/scripts/`. For CXC, the runner reads the verified transcription CSV and endpoint metadata directly, bypassing the old loader's optional comparison with publisher XML/DOCX. Thus the public calculation requires no local paper files. Bibliographic and table sources are retained in the package.

The eight-dimensional Sobol construction is preserved, including coordinates with zero coefficients at shared absorption correlation 1. Reducing the Sobol dimension would change the numerical sample. Output is written under `current/reproduced/`; saved source values remain unchanged. CSV numeric comparisons use relative tolerance 1e-9 and absolute tolerance 1e-11, and the two CNKI tables are checked byte-for-byte.

The archived original scripts include additional historical reporting and auditing entry points. The task table above identifies the workflows executed for this release.
