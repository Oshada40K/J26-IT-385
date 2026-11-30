"""Item analysis for the questionnaire reliability report (calibration/reliability.py)."""
import unittest

import numpy as np
import pandas as pd

from app.component02_personality import psychometric
from app.component02_personality.calibration import reliability


class ItemAnalysisTests(unittest.TestCase):
    def test_flags_the_statement_that_does_not_fit(self):
        rng = np.random.default_rng(1)
        trait = rng.normal(size=500)
        good = {f"Q{k}": np.clip(np.round(3 + trait + rng.normal(scale=0.7, size=500)), 1, 5) for k in range(5)}
        noise = {"BAD": rng.integers(1, 6, size=500)}                 # unrelated to the trait
        r = reliability.item_analysis(pd.DataFrame({**good, **noise}))
        items = {i["id"]: i for i in r["items"]}
        self.assertLess(items["BAD"]["item_total_r"], 0.1)
        self.assertGreater(items["BAD"]["alpha_if_deleted"], r["alpha"])     # removing it helps
        self.assertTrue(all(items[q]["alpha_if_deleted"] < r["alpha"] for q in good))

    def test_reverse_keyed_items_are_flipped(self):
        ids = [i["id"] for i in psychometric.load_instrument()["items"]]
        df = pd.DataFrame([{i: 5 for i in ids}])
        keyed = reliability.keyed_items(df, "CON")
        self.assertEqual(keyed["C1"].iloc[0], 5)                          # "I am always prepared."
        self.assertEqual(keyed["C2"].iloc[0], 1)                          # "I leave my belongings around." (reversed)


if __name__ == "__main__":
    unittest.main()
