"""Build config/text_background.npz: the average feature vector of the Essays texts.

SHAP explains a prediction relative to a baseline ("an average text"). For the text model's linear
classifiers the exact SHAP value of feature i is  w_i * (x_i - E[x_i]),  so the baseline it needs is
just the mean feature vector E[x] over a reference set. This script computes it with the deployed
model's fitted features over all Essays texts and stores it next to the other configuration.

It reuses the Sentence-BERT embedding cache written by build_norms.py, so it takes about a minute
(without the cache, every essay is encoded again, which takes hours on a CPU).

Run from the backend folder:
    venv/Scripts/python.exe -m app.component02_personality.calibration.build_text_background \
        --essays "C:/Users/<you>/Downloads/essays.csv" --cache <same cache folder as build_norms>
"""
import argparse
import warnings
from pathlib import Path

import numpy as np

from .build_norms import read_essays

PKG = Path(__file__).resolve().parents[1]
BACKGROUND_PATH = PKG / "config" / "text_background.npz"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--essays", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True, help="Sentence-BERT cache folder used by build_norms.py")
    args = ap.parse_args()
    warnings.filterwarnings("ignore", category=UserWarning)

    from .. import text_trait
    from ..c2.features import to_matrix

    model = text_trait.get_predictor().model
    sbert = dict(model.features.transformer_list)["sbert"]
    sbert.cache_dir = str(args.cache)                  # serving turns the cache off; use it here
    texts = read_essays(args.essays)["TEXT"].astype(str).tolist()
    X = to_matrix(model.features.transform(texts))
    sbert.cache_dir = ""
    mean = np.asarray(X.mean(axis=0)).ravel().astype(np.float32)
    np.savez_compressed(BACKGROUND_PATH, mean=mean, n=len(texts),
                        feature_names=np.asarray(model.feature_names()))
    print(f"wrote {BACKGROUND_PATH}: mean of {len(texts)} texts x {mean.size} features")


if __name__ == "__main__":
    main()
