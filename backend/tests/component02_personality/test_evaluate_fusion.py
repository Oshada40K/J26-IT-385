"""Baselines and ablation on simulated students (calibration/evaluate_fusion.py)."""
import unittest

import numpy as np
from sklearn.metrics import f1_score

from app.component02_personality import psychometric
from app.component02_personality.calibration import evaluate_fusion as ef
from tests.component02_personality.test_validate_consistency import ITEMS, people

TRAITS = psychometric.TRAITS
RHO = {v: dict.fromkeys(TRAITS, 0.3) for v in ef.TEXT_VARIANTS}


class MacroF1Tests(unittest.TestCase):
    def test_matches_sklearn(self):
        rng = np.random.default_rng(0)
        for _ in range(20):
            y, p = rng.random(50) > 0.4, rng.random(50) > 0.6
            self.assertAlmostEqual(ef.macro_f1(y, p), f1_score(y, p, average="macro"), places=12)

    def test_validity_from_accuracy(self):
        self.assertEqual(ef.validity(0.5), 0.0)
        self.assertEqual(ef.validity(0.4), 0.0)                  # worse than chance is treated as no validity
        self.assertAlmostEqual(ef.validity(1.0), 1.0)


class VerdictTests(unittest.TestCase):
    def test_tiny_significant_gaps_are_not_called_better(self):
        proposed = {"macro_f1": 0.700, "mae": 0.200}
        tiny = {"macro_f1": 0.699, "mae": 0.201, "f1_diff_ci": (0.0005, 0.002), "mae_p": 1e-20}
        clear = {"macro_f1": 0.600, "mae": 0.260, "f1_diff_ci": (0.08, 0.12), "mae_p": 1e-20}
        worse = {"macro_f1": 0.800, "mae": 0.150, "f1_diff_ci": (-0.12, -0.08), "mae_p": 1e-20}
        unclear = {"macro_f1": 0.690, "mae": 0.230, "f1_diff_ci": (-0.01, 0.03), "mae_p": 0.4}
        self.assertEqual(ef._verdict(tiny, proposed), "F1 and MAE: tiny difference")
        self.assertEqual(ef._verdict(clear, proposed), "F1 and MAE: fusion better")
        self.assertEqual(ef._verdict(worse, proposed), "F1 and MAE: fusion worse")
        self.assertEqual(ef._verdict(unclear, proposed), "F1 and MAE: no clear difference")
        self.assertEqual(ef._verdict(proposed, proposed), "–")


class SimulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = ef.calibrate(people(400), n_check=1000)

    def test_calibration_matches_the_real_alpha(self):
        for t, p in self.model["traits"].items():
            self.assertAlmostEqual(p["sim_alpha"], p["real_alpha"], delta=0.03, msg=t)
            self.assertEqual(p["thresholds"].shape, (10, 4))
            self.assertTrue(np.all(np.diff(p["thresholds"], axis=1) >= 0), t)

    def test_simulated_answers_are_valid_and_follow_the_true_trait(self):
        z, answers = ef.simulate_people(self.model, 300, np.random.default_rng(1))
        self.assertEqual(z.shape, (300, 5))
        self.assertEqual(set(answers[0]), set(ITEMS))
        self.assertTrue(all(1 <= v <= 5 for a in answers for v in a.values()))
        instrument = psychometric.load_instrument()
        checks = {c["id"]: c["expected"] for c in instrument["attention_checks"]}
        scores = np.array([[psychometric.score_responses({**a, **checks}, instrument)["traits"][t] for t in TRAITS]
                           for a in answers])
        for j, t in enumerate(TRAITS):                           # reverse keying handled: positive correlation
            self.assertGreater(np.corrcoef(z[:, j], scores[:, j])[0, 1], 0.6, t)

    def test_every_system_and_condition_is_evaluated(self):
        sim = ef.simulate(self.model, 120, RHO, seed=3)
        res = ef.evaluate(sim, n_boot=50)
        self.assertEqual(set(res), set(ef.CONDITIONS))
        for rows in res.values():
            self.assertEqual(set(rows), set(ef.BASELINES + ef.ABLATIONS))
            self.assertNotIn("f1_diff_ci", rows["Proposed fusion"])
            self.assertIn("f1_diff_ci", rows["Questionnaire only"])
            for r in rows.values():
                self.assertTrue(0 <= r["macro_f1"] <= 1 and 0 <= r["mae"] <= 1)
        # the questionnaire is closest to the truth when honest, and faking or careless answering hurts it
        q = {c: res[c]["Questionnaire only"]["mae"] for c in ef.CONDITIONS}
        self.assertLess(q["honest"], q["faked"])
        self.assertLess(q["honest"], q["careless"])
        # behaviour does not depend on how the questionnaire was answered
        self.assertEqual(res["honest"]["Behaviour only"]["mae"], res["faked"]["Behaviour only"]["mae"])

    def test_identical_text_variants_give_identical_ablation_rows(self):
        sim = ef.simulate(self.model, 40, RHO, seed=4, conditions=("honest",))
        est = sim["estimates"]["honest"]
        np.testing.assert_array_equal(est["without TF-IDF"], est["Proposed fusion"])
        np.testing.assert_array_equal(est["without confidence weighting"], est["Simple average"])


if __name__ == "__main__":
    unittest.main()
