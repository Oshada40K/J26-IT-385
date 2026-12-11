# SHAP explanation quality - Component 03

201 profiles (1 real CV fixture + 200 synthetic), O*NET 30.0, seed 20261129. Stability on the first 40 profiles.

| Metric | Mean | SD | 95% CI |
|---|---|---|---|
| Additivity error (points) | 1.55e-05 | 1.31e-05 | 1.37e-05 to 1.73e-05 |
| Features for 80% of SHAP mass (of 21) | 3.47 | 1.84 | 3.21 to 3.72 |
| Features for 90% of SHAP mass (of 21) | 8.97 | 1.81 | 8.72 to 9.22 |
| Top-3 share of SHAP mass | 0.803 | 0.049 | 0.796 to 0.810 |
| Score drop, first 5 deletions, SHAP order | 37.38 | 9.47 | 36.08 to 38.69 |
| Score drop, first 5 deletions, random order | 5.44 | 2.45 | 5.10 to 5.78 |
| Share of random orders beaten by SHAP order | 0.997 | 0.010 | 0.996 to 0.998 |
| Spearman(SHAP, single-feature ablation) | 0.472 | 0.198 | 0.444 to 0.499 |
| Top-factor agreement under CV uncertainty | 1.000 | 0.000 | 1.000 to 1.000 |
| Top-3 overlap (Jaccard) under CV uncertainty | 0.939 | 0.106 | 0.907 to 0.972 |

SHAP-order deletion lowered the score faster than random deletion for 100.0% of profiles.
Sanity check: the synthetic profile's source occupation was in the top 5 for 95.0% of synthetic profiles.

Synthetic profiles measure explanation fidelity to the prototype model, not career validity. Stability uses the insights.py Monte Carlo with all CV skills at medium confidence.
