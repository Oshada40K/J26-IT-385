# Text model: out-of-fold check on Essays (2026-11-30)

Built by `build_norms.py`. 5-fold cross-validation over all 2467 essays, using the deployed model's feature
blocks, block weights and per-trait C. Each essay is scored by a model that did not see it.

| Trait | Accuracy | Macro F1 | Share labelled high | C | P(high) 5th / 50th / 95th percentile |
|---|---|---|---|---|---|
| OPN | 0.639 | 0.639 | 0.52 | 0.1 | 0.25 / 0.49 / 0.79 |
| CON | 0.569 | 0.569 | 0.51 | 0.3 | 0.26 / 0.51 / 0.74 |
| EXT | 0.563 | 0.563 | 0.52 | 0.3 | 0.25 / 0.50 / 0.74 |
| AGR | 0.585 | 0.582 | 0.53 | 0.3 | 0.26 / 0.52 / 0.74 |
| NEU | 0.606 | 0.606 | 0.50 | 0.03 | 0.35 / 0.50 / 0.67 |

Mean macro F1: **0.592** (proposal target for the text estimators: 0.65).

Caveats: C was chosen during training on (part of) the same essays, so these figures can be slightly
optimistic; a final benchmark should use a held-out split that was never used for tuning.

The narrow P(high) spread is why the raw probability cannot be compared with a questionnaire level:
the out-of-fold distribution above is stored in `config/norms.json` and used to turn P(high) into a
percentile.
