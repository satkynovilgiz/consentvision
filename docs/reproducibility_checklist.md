# Reproducibility checklist

- [x] Code for every number, table and figure
- [x] Fixed seeds; two main-run images repeated in a new process with 560 of 560 values identical
- [x] Development and evaluation images separated; pilot used development images only
- [x] Hypotheses, primary outcome and tests committed before the evaluation run (first commit); amendment and erratum recorded
- [x] Raw per-image measurements in `results/*/metrics.csv`; optimization logs in `protection_log.jsonl`
- [x] Sample sizes, intervals, effect sizes and corrected p-values reported; negative results in the abstract
- [x] Third-party files checked by SHA-256 (`scripts/assets.sha256`), licenses listed
- [x] Hardware, runtime and memory reported; library versions in `environment.yml`
- [x] 20 automated tests, including a check of differentiable JPEG against the real codec
- [ ] Reproduced on a second machine
- [ ] GPU notebook executed
- [ ] Result confirmed on the 103 unused evaluation portraits
