"""Shared percentile scale for the questionnaire and the text model (norms.py, config/norms.json)."""
import unittest

from app.component02_personality import norms, psychometric

TRAITS = psychometric.TRAITS
NORMS = norms.load_norms()


class QuestionnaireNormTests(unittest.TestCase):
    def test_table_covers_every_possible_sum_and_rises(self):
        for t in TRAITS:
            table = NORMS["questionnaire"]["percentile_by_keyed_sum"][t]
            self.assertEqual(len(table), 41, t)                        # ten 1-5 items: sums 10..50
            self.assertEqual(table, sorted(table), t)
            self.assertTrue(0 <= table[0] < 0.05 and 0.95 < table[-1] <= 1, t)

    def test_reference_sample_is_large(self):
        self.assertGreater(NORMS["questionnaire"]["n"], 100_000)

    def test_scoring_adds_percentiles(self):
        instrument = psychometric.load_instrument()
        answers = {i["id"]: 3 for i in instrument["items"]}
        answers.update({c["id"]: c["expected"] for c in instrument["attention_checks"]})
        r = psychometric.score_responses(answers, instrument)
        for t in TRAITS:
            self.assertEqual(r["traits"][t], 0.5)                     # the raw level stays as before
            self.assertEqual(r["percentiles"][t], norms.questionnaire_percentile(t, 30, 10))

    def test_wrong_item_count_is_a_config_error(self):
        with self.assertRaises(RuntimeError):
            norms.questionnaire_percentile("OPN", 30, 12)


class TextNormTests(unittest.TestCase):
    def test_percentile_rises_with_probability_and_stays_in_range(self):
        for t in TRAITS:
            values = [norms.text_percentile(t, p) for p in (0.0, 0.3, 0.5, 0.7, 1.0)]
            self.assertEqual(values, sorted(values), t)
            self.assertEqual(values[0], 0.0)
            self.assertEqual(values[-1], 1.0)

    def test_median_model_score_is_the_50th_percentile(self):
        for t in TRAITS:
            median = NORMS["text"]["quantiles"][t][50]
            self.assertAlmostEqual(norms.text_percentile(t, median), 0.5, places=2)


if __name__ == "__main__":
    unittest.main()
