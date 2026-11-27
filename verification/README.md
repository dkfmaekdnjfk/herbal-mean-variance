# Release verification

The report `numerical_reproduction.json` and task logs record execution from a copied public package, outside the private project directory. The five tasks described in `../current/reproduction/README.md` recompute the supplied numerical analyses and compare them with stored results.

`package_audit.json` records file counts, sizes, Python syntax and Markdown link checks, local absolute-path scanning, and source-file hashes. These package checks are separate from numerical reproduction. `../MANIFEST.json` records published file hashes; running reproduction writes new files only under `current/reproduced/`, which is ignored by Git.
