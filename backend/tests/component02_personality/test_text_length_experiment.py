"""Helpers of the student-length training experiment (calibration/text_length_experiment.py)."""
import hashlib
import unittest

import numpy as np

from app.component02_personality.calibration import text_length_experiment as tle


class PieceTests(unittest.TestCase):
    def test_pieces_are_whole_windows_and_drop_the_short_remainder(self):
        text = " ".join(f"w{i}" for i in range(1000))             # 1000 words
        two = tle.piece_texts(text, 2)                              # 360-word pieces
        self.assertEqual([len(p.split()) for p in two], [360, 360])
        self.assertEqual(two[1].split()[0], "w360")                 # consecutive, no overlap
        self.assertEqual(len(tle.piece_texts(text, 3)), 1)          # 540 words fit once
        self.assertEqual(tle.piece_texts("too short", 2), [])

    def test_piece_vector_is_the_normalised_mean_of_its_windows(self):
        text = " ".join(f"w{i}" for i in range(360))
        windows = tle.windows(text)
        self.assertEqual(len(windows), 2)
        store = {hashlib.md5(w.encode()).hexdigest(): v
                 for w, v in zip(windows, (np.array([1.0, 0.0]), np.array([0.0, 1.0])))}
        np.testing.assert_allclose(tle.doc_vector(text, store), np.array([1, 1]) / np.sqrt(2))


if __name__ == "__main__":
    unittest.main()
