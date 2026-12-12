# Personality Consistency Score: validation with simulated faking (2026-12-01)

Built by `validate_consistency.py` (proposal 3.5, stage 3). 2,000 simulated participants: real questionnaire answers
from the IPIP-FFM data (taken as honest), simulated scenario choices and writing scores, then the questionnaire
faked towards socially desirable answers at four strengths **while the behaviour stays the same**. Everything is
scored by the real Component 2 code (questionnaire + norms, scenario key, fusion 0.2-draft).

![PCS by faking level](consistency_validation.png)

## Main result

| Faking level | Mean PCS (95% CI) | Bands High / Moderate / Low | Flagged traits per person | Lower than own honest PCS | AUC vs honest | Wilcoxon p | Flags in the expected direction |
|---|---|---|---|---|---|---|---|
| honest (real answers, unchanged) | 0.760 ± 0.003 | 57% / 42% / 1% | 1.25 | – | – | – | – |
| mild (half of the statements moved 1 step) | 0.725 ± 0.004 | 40% / 57% / 3% | 1.63 | 70% | 0.62 | 3.7e-97 | 89% |
| moderate (every statement moved 1 step) | 0.650 ± 0.004 | 15% / 71% / 14% | 2.40 | 83% | 0.81 | 9.3e-228 | 98% |
| strong (every statement moved 2 steps) | 0.530 ± 0.004 | 1% / 41% / 58% | 3.52 | 96% | 0.97 | 0.0e+00 | 100% |

* **Lower than own honest PCS**: share of people whose score fell when only their questionnaire was faked.
* **AUC**: how well the score separates faked from honest profiles (0.5 = chance, 1 = perfect).
* **Expected direction**: faked traits should read "self-report higher" (Neuroticism: "behaviour higher").

## Per trait

| Trait | Flagged (honest) | Flagged (strong faking) | Questionnaire–behaviour correlation (honest) | Text-model validity rho used |
|---|---|---|---|---|
| Openness | 28% | 88% | 0.41 | 0.42 |
| Conscientiousness | 27% | 80% | 0.33 | 0.22 |
| Extraversion | 25% | 64% | 0.32 | 0.20 |
| Agreeableness | 23% | 68% | 0.38 | 0.26 |
| Neuroticism | 22% | 52% | 0.40 | 0.33 |

## Flag threshold

The current threshold (`config/fusion.json`) flags a trait when the difference is at least **0.35**.
A threshold that flags only 10% of honest traits would be **0.49**.
Honest people are flagged too because the behavioural measures are noisy (see the correlations above);
the threshold trades missed faking against false alarms and should be agreed with the supervisor.

## Sensitivity: how good must the scenarios be?

The scenario key is still a draft, so its validity is unknown. Results for other scenario validities (rho_sjt):

| rho_sjt | Mean PCS honest | Mean PCS strong faking | AUC strong vs honest |
|---|---|---|---|
| 0.20 | 0.743 | 0.532 | 0.95 |
| 0.35 | 0.760 | 0.530 | 0.97 |
| 0.50 | 0.773 | 0.533 | 0.98 |

## Settings and assumptions

* Seed 42; scenario validity rho_sjt = 0.35 (main run); choice sharpness beta = 1.5;
  400 words of writing (full text confidence).
* Text-model validity per trait from its out-of-fold accuracy on Essays (`report.md`), rho = sin(pi(accuracy - 0.5)).
* The real questionnaire answers are treated as honest; some of those people may already have faked.
* People already at the top of the scale cannot be faked further (ceiling), which weakens the effect for them.
* This tests the mechanism, not real students: the real-data checks (questionnaire–behaviour correlations on the
  study sample, and expert ratings of flagged profiles) follow after data collection.
