"""The text model is loaded once, even when several requests arrive at the same time (text_trait.py)."""
import threading
import time
import unittest
from unittest.mock import patch

from app.component02_personality import text_trait


class LoadOnceTests(unittest.TestCase):
    def setUp(self):
        self.saved = text_trait._predictor
        text_trait._predictor = None

    def tearDown(self):
        text_trait._predictor = self.saved

    def test_simultaneous_first_requests_share_one_load(self):
        loads = []

        def slow_load():
            loads.append(1)
            time.sleep(0.3)                     # long enough for every thread to arrive while loading
            return object()

        results = []
        with patch.object(text_trait, "_load", slow_load):
            threads = [threading.Thread(target=lambda: results.append(text_trait.get_predictor())) for _ in range(8)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(len(loads), 1)
        self.assertEqual(len({id(r) for r in results}), 1)
        self.assertEqual(len(results), 8)


if __name__ == "__main__":
    unittest.main()
