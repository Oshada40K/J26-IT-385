"""Simulated-faking validation of the Personality Consistency Score (calibration/validate_consistency.py)."""
import unittest

import numpy as np
import pandas as pd

from app.component02_personality import psychometric
from app.component02_personality.calibration import validate_consistency as vc

INSTRUMENT = psychometric.load_instrument()
ITEMS = [i["id"] for i in INSTRUMENT["items"]]


def people(n=60, seed=0):
    """Synthetic respondents: each item = 3 + keyed latent trait + noise, on 1-5."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        z = {t: rng.normal() for t in psychometric.TRAITS}
        rows.append({i["id"]: int(np.clip(round(3 + i["key"] * z[i["trait"]] + rng.normal(scale=0.8)), 1, 5))
                     for i in INSTRUMENT["items"]})
    return pd.DataFrame(rows)[ITEMS]


class FakingTests(unittest.TestCase):
    def test_faking_moves_every_trait_towards_the_desirable_end(self):
        answers = {i: 3 for i in ITEMS}
        checks = {c["id"]: c["expected"] for c in INSTRUMENT["attention_checks"]}
        honest = psychometric.score_responses({**answers, **checks}, INSTRUMENT)["traits"]
        faked = psychometric.score_responses({**vc.fake(answers, "strong", np.random.default_rng(0)), **checks}, INSTRUMENT)["traits"]
        for t in ("OPN", "CON", "EXT", "AGR"):
            self.assertGreater(faked[t], honest[t], t)
        self.assertLess(faked["NEU"], honest["NEU"])

    def test_honest_level_changes_nothing(self):
        answers = {i: 2 for i in ITEMS}
        self.assertEqual(vc.fake(answers, "honest", np.random.default_rng(0)), answers)

    def test_text_validity_follows_the_measured_accuracy(self):
        rho = vc.text_validity()
        self.assertEqual(set(rho), set(psychometric.TRAITS))
        self.assertTrue(all(0 < r < 1 for r in rho.values()))
        self.assertGreater(rho["OPN"], rho["EXT"])            # OPN has the highest accuracy in report.md


class SimulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = vc.run(people(), seed=1)
        cls.summary = vc.summarise(cls.results)

    def test_score_falls_steadily_as_faking_gets_stronger(self):
        means = [self.summary["levels"][l]["mean"] for l in vc.LEVELS]
        self.assertEqual(means, sorted(means, reverse=True))
        self.assertGreater(self.summary["levels"]["strong"]["auc"], 0.8)

    def test_strong_faking_is_flagged_in_the_expected_direction(self):
        self.assertGreater(self.summary["levels"]["strong"]["right_direction"], 0.9)

    def test_behaviour_is_held_constant_across_levels(self):
        r = self.results
        for t in psychometric.TRAITS:
            per_person = r.groupby("person")[f"{t}_beh"].nunique()
            self.assertTrue((per_person == 1).all(), t)


if __name__ == "__main__":
    unittest.main()
