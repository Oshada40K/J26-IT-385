# Text model: training on student-length texts (2026-12-01)

Built by `text_length_experiment.py`. 2467 Essays, 5-fold cross-validation over essays (all pieces of an essay in
the same fold). Macro F1 per trait, averaged over folds. Both recipes use the deployed feature set, block weights
and per-trait C; only the training texts differ. Students write about 320-600 words (4 answers of 80-150 words).

### Tested on 360-word pieces (3,220 pieces)

| Trait | A: trained on whole essays | B: trained on student-length pieces | Change |
|---|---|---|---|
| OPN | 0.623 | 0.609 | -0.014 |
| CON | 0.552 | 0.553 | +0.000 |
| EXT | 0.557 | 0.560 | +0.003 |
| AGR | 0.553 | 0.553 | +0.000 |
| NEU | 0.592 | 0.590 | -0.003 |
| **Mean** | **0.576** | **0.573** | **-0.003** |

### Tested on 540-word pieces (1,728 pieces)

| Trait | A: trained on whole essays | B: trained on student-length pieces | Change |
|---|---|---|---|
| OPN | 0.638 | 0.625 | -0.013 |
| CON | 0.553 | 0.536 | -0.017 |
| EXT | 0.563 | 0.566 | +0.003 |
| AGR | 0.559 | 0.557 | -0.002 |
| NEU | 0.587 | 0.592 | +0.005 |
| **Mean** | **0.580** | **0.575** | **-0.005** |

Conclusion
* Training on student-length pieces did not improve accuracy on student-length text (mean change -0.003 at 360
  words, -0.005 at 540 words, within fold-to-fold noise). The deployed model (A, trained on whole essays) is kept.
* Shorter writing costs little: about 0.58 on 360-540 words vs 0.59 on whole essays, so the 4 x 80-word minimum
  keeps most of the model's accuracy.

Notes
* Pieces inherit their essay's labels; a piece carries less evidence than the whole essay, so scores on pieces are
  expected to be below the whole-essay figure in `report.md`.
* C was tuned for whole essays; tuning it for pieces could change B slightly.
* Switching the deployed model also needs `build_norms.py` (text part) and `build_text_background.py` re-run, since
  both describe the deployed model.
