# Baselines and ablation (proposal 3.5, stage 2) (2026-12-01)

Built by `evaluate_fusion.py`. Everything is scored by the real Component 2 code (questionnaire + norms, scenario
key 0.1-draft, fusion 0.2-draft).

## Summary

* **Writing model**: Sentence-BERT carries most of the accuracy (-0.018 macro F1 without it); TF-IDF and the style
  features add little to accuracy (-0.003 each) but are the readable evidence behind "Why this score?".
* **Faked answering** (the case the fusion is designed for): the proposed fusion is the best of all four systems
  (macro F1 0.678 vs 0.565 questionnaire only, 0.602 behaviour only, 0.672 simple average), and every part
  (scenarios, writing, confidence weighting) adds to it.
* **Honest answering**: the questionnaire alone is closest to the truth (0.877 vs 0.832); the weaker behavioural
  measures pull the fused profile away from it. Without the scenarios the fusion would be at 0.859, so the scenario
  weight (0.7, higher than the writing's 0.4) is too high for a draft key of unknown validity.
* **Careless answering**: the fusion beats the questionnaire (0.543 vs 0.432) but not behaviour alone (0.602),
  because a questionnaire that fails the attention checks still keeps half weight.
* The objective "superior to both single-modality baselines" is met for faked answering only. Settings to discuss
  (each one number in `config/fusion.json`): a lower scenario weight until the key is expert-reviewed, and a lower
  weight for a questionnaire that fails the attention checks.

## 1. Writing model: removing one part at a time (real Essays data)

2,467 Essays, 5-fold cross-validation (same folds as `build_norms.py`), deployed block weights and
per-trait C. Macro F1:

| Writing model | OPN | CON | EXT | AGR | NEU | Mean | Change |
|---|---|---|---|---|---|---|---|
| Deployed model | 0.639 | 0.569 | 0.563 | 0.582 | 0.606 | **0.592** | – |
| without TF-IDF | 0.638 | 0.565 | 0.561 | 0.578 | 0.604 | **0.589** | -0.003 |
| without Sentence-BERT | 0.616 | 0.564 | 0.547 | 0.572 | 0.571 | **0.574** | -0.018 |
| without style features | 0.635 | 0.565 | 0.572 | 0.574 | 0.599 | **0.589** | -0.003 |

## 2. Whole system on simulated students with a known true personality

2,000 simulated students. Each has a true trait level; their questionnaire answers, scenario choices and writing
scores are generated from it (see "How the students are simulated"). Each system's estimate is compared with the
truth: **macro F1** of high/low (estimate at least 0.5 vs true level above average) and **MAE** (mean absolute
difference from the true percentile, 0-1; lower is better). "Fusion minus this" is the proposed fusion's macro F1
minus this system's, with a 95% paired bootstrap interval: an interval above 0 means the fusion is better.
"Without confidence weighting" is the same calculation as the simple average. With 2,000 students even very small
gaps are statistically significant, so a significant gap below 0.005 is reported as a "tiny difference".

### Honest answering: real-style answers, unchanged

Baselines (proposal 3.3)

| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |
|---|---|---|---|---|---|
| Questionnaire only | 0.877 | -0.052 to -0.038 | 0.088 | 1.2e-215 | F1 and MAE: fusion worse |
| Behaviour only | 0.602 | +0.222 to +0.240 | 0.240 | < 1e-300 | F1 and MAE: fusion better |
| Simple average | 0.837 | -0.008 to -0.001 | 0.134 | 2.1e-07 | F1 and MAE: tiny difference |
| **Proposed fusion** | 0.832 | – | 0.135 | – | – |

Ablation: the proposed fusion without one part

| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |
|---|---|---|---|---|---|
| **Proposed fusion** | 0.832 | – | 0.135 | – | – |
| without TF-IDF | 0.832 | +0.000 to +0.000 | 0.136 | < 1e-300 | F1: no clear difference; MAE: tiny difference |
| without Sentence-BERT | 0.829 | +0.002 to +0.004 | 0.137 | < 1e-300 | F1 and MAE: tiny difference |
| without style features | 0.832 | -0.000 to +0.001 | 0.136 | 1.5e-196 | F1: no clear difference; MAE: tiny difference |
| without scenarios | 0.859 | -0.034 to -0.020 | 0.110 | 2.7e-134 | F1 and MAE: fusion worse |
| without writing | 0.827 | +0.000 to +0.011 | 0.132 | 3.9e-10 | F1: fusion better; MAE: tiny difference |
| without confidence weighting | 0.837 | -0.008 to -0.001 | 0.134 | 2.1e-07 | F1 and MAE: tiny difference |

### Faked answering: every statement moved 1 step towards the desirable answer

Baselines (proposal 3.3)

| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |
|---|---|---|---|---|---|
| Questionnaire only | 0.565 | +0.103 to +0.121 | 0.282 | 6.6e-279 | F1 and MAE: fusion better |
| Behaviour only | 0.602 | +0.064 to +0.088 | 0.240 | 9.8e-96 | F1 and MAE: fusion better |
| Simple average | 0.672 | +0.001 to +0.010 | 0.196 | 2.6e-03 | F1: fusion better; MAE: tiny difference |
| **Proposed fusion** | 0.678 | – | 0.196 | – | – |

Ablation: the proposed fusion without one part

| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |
|---|---|---|---|---|---|
| **Proposed fusion** | 0.678 | – | 0.196 | – | – |
| without TF-IDF | 0.678 | +0.000 to +0.001 | 0.196 | 5.1e-309 | F1: no clear difference; MAE: tiny difference |
| without Sentence-BERT | 0.673 | +0.003 to +0.006 | 0.197 | 3.5e-301 | F1 and MAE: tiny difference |
| without style features | 0.677 | -0.000 to +0.001 | 0.196 | 1.1e-167 | F1: no clear difference; MAE: tiny difference |
| without scenarios | 0.605 | +0.064 to +0.081 | 0.226 | 2.7e-128 | F1 and MAE: fusion better |
| without writing | 0.668 | +0.003 to +0.016 | 0.205 | 4.7e-48 | F1 and MAE: fusion better |
| without confidence weighting | 0.672 | +0.001 to +0.010 | 0.196 | 2.6e-03 | F1: fusion better; MAE: tiny difference |

### Careless answering: random answers (attention checks mostly failed)

Baselines (proposal 3.3)

| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |
|---|---|---|---|---|---|
| Questionnaire only | 0.432 | +0.101 to +0.121 | 0.330 | 6.1e-252 | F1 and MAE: fusion better |
| Behaviour only | 0.602 | -0.066 to -0.050 | 0.240 | 3.3e-22 | F1 and MAE: fusion worse |
| Simple average | 0.497 | +0.039 to +0.053 | 0.260 | 9.0e-69 | F1 and MAE: fusion better |
| **Proposed fusion** | 0.543 | – | 0.250 | – | – |

Ablation: the proposed fusion without one part

| System | Macro F1 | Fusion minus this (95% CI) | MAE | Wilcoxon p (MAE) | Verdict |
|---|---|---|---|---|---|
| **Proposed fusion** | 0.543 | – | 0.250 | – | – |
| without TF-IDF | 0.542 | +0.000 to +0.001 | 0.250 | < 1e-300 | F1 and MAE: tiny difference |
| without Sentence-BERT | 0.538 | +0.004 to +0.007 | 0.252 | < 1e-300 | F1: fusion better; MAE: tiny difference |
| without style features | 0.542 | +0.000 to +0.002 | 0.250 | 2.9e-212 | F1 and MAE: tiny difference |
| without scenarios | 0.498 | +0.035 to +0.054 | 0.268 | 9.6e-56 | F1 and MAE: fusion better |
| without writing | 0.510 | +0.026 to +0.041 | 0.274 | 3.3e-155 | F1 and MAE: fusion better |
| without confidence weighting | 0.497 | +0.039 to +0.053 | 0.260 | 9.0e-69 | F1 and MAE: fusion better |

### Per trait (honest answering, macro F1)

| Trait | Questionnaire only | Behaviour only | Simple average | Proposed fusion |
|---|---|---|---|---|
| Openness | 0.856 | 0.568 | 0.831 | 0.817 |
| Conscientiousness | 0.863 | 0.589 | 0.821 | 0.811 |
| Extraversion | 0.903 | 0.619 | 0.848 | 0.848 |
| Agreeableness | 0.864 | 0.613 | 0.843 | 0.843 |
| Neuroticism | 0.897 | 0.620 | 0.841 | 0.841 |

### Sensitivity: how good must the scenarios be?

The scenario key is still a draft, so its validity (rho_sjt, correlation of the scenario tendency with the true
trait) is unknown. Macro F1 as questionnaire only / proposed fusion:

| rho_sjt | Honest | Faked | Careless |
|---|---|---|---|
| 0.20 | 0.877 / 0.826 | 0.565 / 0.665 | 0.432 / 0.516 |
| 0.35 | 0.877 / 0.832 | 0.565 / 0.678 | 0.432 / 0.543 |
| 0.50 | 0.877 / 0.839 | 0.565 / 0.694 | 0.432 / 0.564 |
| 0.70 | 0.877 / 0.852 | 0.565 / 0.709 | 0.432 / 0.600 |

## How the students are simulated

* **True personality**: five correlated z-scores with the trait correlations of the IPIP-FFM data.
* **Questionnaire**: a one-factor model per trait fitted to 20,000 real IPIP-FFM respondents: every
  statement keeps its real answer distribution and its loading, scaled so the simulated Cronbach's alpha matches
  the real one:

  | Trait | Real alpha | Simulated alpha |
  |---|---|---|
  | Openness | 0.801 | 0.801 |
  | Conscientiousness | 0.828 | 0.826 |
  | Extraversion | 0.898 | 0.898 |
  | Agreeableness | 0.844 | 0.849 |
  | Neuroticism | 0.874 | 0.877 |

* **Scenarios**: tendency = rho_sjt x true trait + noise (rho_sjt = 0.35), one option drawn per scenario
  with choice sharpness beta = 1.5 (as in `validate_consistency.py`).
* **Writing**: percentile = Phi(rho x true trait + noise), 400 words. rho per trait and per writing-model
  variant comes from that variant's accuracy in part 1: rho = sin(pi(accuracy - 0.5)).
* **Faked**: every statement moved 1 step towards the socially desirable answer; **careless**: every statement and
  attention check answered at random.
* Seed 42; 1000 bootstrap resamples.

## Limitations

* The truth is simulated, so this tests the mechanism under stated assumptions, not real students. Real students
  have no ground truth; on the study data the same systems can be compared for agreement and for the expert-rated
  consistency cases (stage 3).
* The questionnaire is simulated as a clean measure of the true trait, so on honest answers it is close to the
  truth by design; behavioural evidence can only add value where the self-report is distorted (faking, careless
  answering) or when the behavioural measures are strong.
* Writing validity comes from Essays (stream-of-consciousness writing by US students), not from the students' own
  answers to the four prompts.
