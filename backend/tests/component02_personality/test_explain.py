"""SHAP explanations: exact, additive, traced to answers, and ranked across sources (explain.py, c2/explain_text.py)."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import LogisticRegression

from app.component02_personality import explain, fusion, norms, psychometric, sjt
from app.component02_personality.c2 import explain_text
from app.component02_personality.text_trait import MODEL_PATH

TRAITS = psychometric.TRAITS
INSTRUMENT = psychometric.load_instrument()
KEY = sjt.load_key()


def answers(value=4):
    r = {i["id"]: value for i in INSTRUMENT["items"]}
    r.update({c["id"]: c["expected"] for c in INSTRUMENT["attention_checks"]})
    r.update({"C1": 5, "C2": 1, "O2": 5})                 # some variety
    return r


CHOICES = {s["id"]: s["options"][k % len(s["options"])]["id"] for k, s in enumerate(KEY["scenarios"])}


class QuestionnaireAndScenarioTests(unittest.TestCase):
    def test_statement_effects_add_up_to_the_level_above_the_average_person(self):
        level = psychometric.score_responses(answers(), INSTRUMENT)["traits"]
        effects = explain.questionnaire_effects(answers(), INSTRUMENT)
        means = norms.load_norms()["questionnaire"]["item_means"]
        for t in TRAITS:
            items = [i for i in INSTRUMENT["items"] if i["trait"] == t]
            average_level = (sum(means[i["id"]] for i in items) / len(items) - 1) / 4
            self.assertAlmostEqual(sum(e["effect"] for e in effects[t]), level[t] - average_level, places=3)

    def test_agreeing_less_than_most_people_lowers_the_score(self):
        """Most people answer 4.07 to "I have a vivid imagination", so "Agree" (4) is slightly below average."""
        r = answers()
        r["O3"] = 4
        o3 = next(e for e in explain.questionnaire_effects(r, INSTRUMENT)["OPN"] if e["id"] == "O3")
        self.assertLess(o3["effect"], 0)

    def test_reverse_keyed_statement_lowers_the_trait_when_agreed_with(self):
        c2 = next(e for e in explain.questionnaire_effects(answers(), INSTRUMENT)["CON"] if e["id"] == "C2")
        self.assertTrue(c2["reverse_keyed"])                   # "I leave my belongings around." answered 1
        self.assertGreater(c2["effect"], 0)

    def test_scenario_effects_add_up_to_the_tendency(self):
        tendency = sjt.score_responses(CHOICES, KEY)["traits"]
        effects = explain.sjt_effects(CHOICES, KEY)
        for t, (lo, hi, _) in sjt.trait_ranges(KEY).items():
            baseline = (sum(np.mean([o["weights"].get(t, 0) for o in s["options"]]) for s in KEY["scenarios"]) - lo) / (hi - lo)
            self.assertAlmostEqual(sum(e["effect"] for e in effects[t]), tendency[t] - baseline, places=3)


class LinearShapTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.background = rng.normal(size=(200, 6))
        y = (self.background[:, 0] - self.background[:, 2] > 0).astype(int)
        clf = LogisticRegression().fit(self.background, y)
        self.model = SimpleNamespace(classifiers={t: clf for t in TRAITS})
        self.clf, self.x = clf, rng.normal(size=(1, 6))

    def test_values_add_up_to_the_models_log_odds(self):
        phi, base = explain_text.shap_values(self.model, self.x, self.background.mean(axis=0))["OPN"]
        self.assertAlmostEqual(base + phi.sum(), self.clf.decision_function(self.x)[0], places=8)

    def test_matches_the_shap_library(self):
        try:
            import shap
        except ImportError:
            self.skipTest("shap is not installed")
        # Use every background row: shap's default masker subsamples 100 rows, which shifts the mean.
        masker = shap.maskers.Independent(self.background, max_samples=len(self.background))
        reference = shap.LinearExplainer(self.clf, masker).shap_values(self.x)[0]
        phi, _ = explain_text.shap_values(self.model, self.x, self.background.mean(axis=0))["OPN"]
        np.testing.assert_allclose(phi, reference, atol=1e-8)


@unittest.skipUnless(MODEL_PATH.exists(), "text model file is not present (it is not in git)")
class RealTextModelTests(unittest.TestCase):
    """The deployed model, with Sentence-BERT replaced by fixed vectors so the test is fast and offline."""

    def test_explanation_is_exact_and_traced_to_answers(self):
        from app.component02_personality.c2.features import SbertBlock
        from app.component02_personality.text_trait import get_predictor

        def fake_encode(self, chunks):
            rng = np.random.default_rng(len(chunks))
            v = rng.normal(size=(len(chunks), 768))
            return v / np.linalg.norm(v, axis=1, keepdims=True)

        texts = ["I always plan my week and finish my assignments before the deadline with my team.",
                 "When things go wrong I feel stressed and worried, but I talk to friends and try again."]
        with patch.object(SbertBlock, "_encode_chunks", fake_encode), patch.object(SbertBlock, "_get_model", lambda self: None):
            probs, ex = get_predictor().predict_explained(texts)
        for t in TRAITS:
            logit = np.log(probs[t] / (1 - probs[t]))
            self.assertAlmostEqual(ex[t]["log_odds"], logit, places=3)
            self.assertEqual([a["index"] for a in ex[t]["answers"]], [0, 1])
            words_used = sum(a["effect"] for a in ex[t]["answers"])
            self.assertAlmostEqual(words_used, ex[t]["groups"]["words_used"], places=3)
        traced = {w["word"] for a in ex["CON"]["answers"] for w in a["words"]}
        self.assertTrue(traced)
        for a in ex["CON"]["answers"]:
            for w in a["words"]:
                self.assertIn(w["word"].split()[0], texts[a["index"]].lower())


class RankingTests(unittest.TestCase):
    def test_every_trait_has_at_least_three_ranked_pieces_of_evidence(self):
        q = psychometric.score_responses(answers(), INSTRUMENT)
        s = sjt.score_responses(CHOICES, KEY)
        fused = fusion.combine(q, s, None)
        result = explain.build(fused, answers(), CHOICES, None)
        for t in TRAITS:
            top = result[t]["top_evidence"]
            self.assertGreaterEqual(len(top), 3, t)
            self.assertEqual([i["impact"] for i in top], sorted((i["impact"] for i in top), reverse=True))
            self.assertAlmostEqual(sum(result[t]["source_weights"].values()), 1.0, places=2)
            self.assertTrue({i["source"] for i in top} <= {"questionnaire", "situational_judgement"})

    def test_questionnaire_only_evidence_is_all_statements(self):
        fused = fusion.combine(psychometric.score_responses(answers(), INSTRUMENT))
        result = explain.build(fused, answers())
        for t in TRAITS:
            self.assertTrue(all(i["kind"] == "statement" for i in result[t]["top_evidence"]))
            self.assertIsNone(result[t]["scenarios"])


if __name__ == "__main__":
    unittest.main()
