"""Latency test helpers (calibration/load_test.py); the test itself needs a running backend."""
import random
import unittest

from app.component02_personality import psychometric, sjt
from app.component02_personality.calibration import load_test as lt
from app.component02_personality.router import check_writing


class PayloadTests(unittest.TestCase):
    def test_payload_is_a_valid_complete_assessment(self):
        body = lt.payload(random.Random(0))
        q = psychometric.score_responses(body["questionnaire"], psychometric.load_instrument())
        self.assertTrue(q["attention_passed"])
        sjt.score_responses(body["sjt"], sjt.load_key())                # raises if a choice is unknown
        self.assertEqual(check_writing(body["answers"]), body["answers"])  # 4 answers within the word limits

    def test_every_request_has_different_writing(self):
        rng = random.Random(0)
        answers = [a for _ in range(50) for a in lt.payload(rng)["answers"]]
        self.assertEqual(len(set(answers)), len(answers))            # no embedding-cache hits


class PercentileTests(unittest.TestCase):
    def test_nearest_rank(self):
        values = list(range(1, 101))                                  # 1..100
        self.assertEqual(lt.percentile(values, 95), 95)
        self.assertEqual(lt.percentile(values, 50), 50)
        self.assertEqual(lt.percentile(values, 100), 100)
        self.assertEqual(lt.percentile([4.3, 1.0, 2.0, 2.1, 2.08], 95), 4.3)


if __name__ == "__main__":
    unittest.main()
