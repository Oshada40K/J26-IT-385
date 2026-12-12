"""Does the text model do better on student-length writing if it is TRAINED on student-length texts?

Students write 4 answers of at least 80 words (config/writing.json), so about 320-600 words in total,
while the deployed model was trained on whole Essays (~650 words). This experiment cuts every essay
into consecutive pieces of student length and compares, with 5-fold cross-validation over ESSAYS
(all pieces of one essay stay in the same fold, so nothing leaks):

    A  current recipe  - trained on whole essays          - tested on pieces of 360 and 540 words
    B  length-matched  - trained on 360- and 540-word pieces - tested on the same pieces

Both use the deployed feature set (TF-IDF + Sentence-BERT + psycholinguistic, same block weights)
and the deployed per-trait C, so only the training texts differ.

Sentence-BERT is the slow part. Every essay is split into the model's 180-word windows and each
window is encoded ONCE (saved to --cache as it goes, so an interrupted run resumes). A piece made of
whole windows then has exactly the embedding the model would compute for it (the mean of its windows),
so all piece lengths come from one encoding pass.

    venv/Scripts/python.exe -m app.component02_personality.calibration.text_length_experiment \
        --essays "C:/Users/<you>/Downloads/essays.csv" --cache <folder>
Writes text_length_experiment.md next to this file.
"""
import argparse
import hashlib
import time
import warnings
from datetime import date
from pathlib import Path

import numpy as np
from sklearn.base import clone
from sklearn.metrics import f1_score
from sklearn.model_selection import KFold

from ..c2.features import chunk_words, to_matrix
from ..c2.text_model import make_classifier
from .build_norms import ESSAYS_LABEL, SEED, read_essays

TRAITS = ["OPN", "CON", "EXT", "AGR", "NEU"]
WINDOW = 180                                  # the deployed Sentence-BERT window (SbertBlock.chunk_size)
PIECE_WINDOWS = {360: 2, 540: 3}              # piece length in words -> whole windows
HERE = Path(__file__).parent


def windows(text: str) -> list[str]:
    return chunk_words(text, WINDOW)


def encode_windows(texts: list[str], model, cache: Path, batch: int = 64) -> dict[str, np.ndarray]:
    """Embedding of every 180-word window, keyed by md5(window). Saved after each batch (resumable)."""
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / "essay_windows.npz"
    store = dict(np.load(path)) if path.exists() else {}
    todo = list(dict.fromkeys(w for t in texts for w in windows(t) if hashlib.md5(w.encode()).hexdigest() not in store))
    print(f"{len(store)} windows cached, {len(todo)} to encode", flush=True)
    start = time.time()
    for i in range(0, len(todo), batch):
        part = todo[i:i + batch]
        vecs = model.encode(part, batch_size=32, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
        store.update({hashlib.md5(w.encode()).hexdigest(): v.astype(np.float32) for w, v in zip(part, vecs)})
        np.savez(path, **store)
        done = i + len(part)
        rate = done / (time.time() - start)
        print(f"  {done}/{len(todo)} windows, ~{(len(todo) - done) / rate / 60:.0f} min left", flush=True)
    return store


def piece_texts(text: str, k: int) -> list[str]:
    """Consecutive pieces of k whole windows (a short final remainder is dropped)."""
    words = text.split()
    size = k * WINDOW
    return [" ".join(words[i:i + size]) for i in range(0, len(words) - size + 1, size)]


def doc_vector(text: str, store: dict) -> np.ndarray:
    """What SbertBlock computes for ``text``: the normalised mean of its window embeddings."""
    v = np.mean([store[hashlib.md5(w.encode()).hexdigest()] for w in windows(text)], axis=0)
    return v / (np.linalg.norm(v) + 1e-12)


def experiment(texts, labels, base_features, C, store, folds=5):
    """Mean macro F1 per (recipe, test length, trait) over essay-level folds."""
    kf = KFold(n_splits=folds, shuffle=True, random_state=SEED)
    scores = {}
    for fold, (tr, va) in enumerate(kf.split(texts), 1):
        test = {L: [(p, i) for i in va for p in piece_texts(texts[i], k)] for L, k in PIECE_WINDOWS.items()}
        recipes = {
            "A_whole_essays": [(texts[i], i) for i in tr],
            "B_student_length": [(p, i) for i in tr for k in PIECE_WINDOWS.values() for p in piece_texts(texts[i], k)],
        }
        for recipe, train in recipes.items():
            features = clone(base_features)
            sbert = dict(features.transformer_list)["sbert"]
            sbert.cache_dir = ""
            needed = [t for t, _ in train] + [p for pieces in test.values() for p, _ in pieces]
            sbert._cache = {hashlib.md5(t.encode("utf-8")).hexdigest(): doc_vector(t, store) for t in needed}
            train_texts = [t for t, _ in train]
            features.fit(train_texts)
            X_tr = to_matrix(features.transform(train_texts))
            X_te = {L: to_matrix(features.transform([p for p, _ in pieces])) for L, pieces in test.items()}
            for t in TRAITS:
                y_tr = labels[t][[i for _, i in train]]
                clf = make_classifier(C[t], SEED).fit(X_tr, y_tr)
                for L, pieces in test.items():
                    y_te = labels[t][[i for _, i in pieces]]
                    f1 = f1_score(y_te, clf.predict(X_te[L]), average="macro")
                    scores.setdefault((recipe, L, t), []).append(f1)
        print(f"fold {fold}/{folds} done", flush=True)
    return {k: float(np.mean(v)) for k, v in scores.items()}


def write_report(scores: dict, n: int, pieces: dict, path: Path) -> None:
    lines = []
    for L in PIECE_WINDOWS:
        a = [scores[("A_whole_essays", L, t)] for t in TRAITS]
        b = [scores[("B_student_length", L, t)] for t in TRAITS]
        lines.append(f"\n### Tested on {L}-word pieces ({pieces[L]:,} pieces)\n\n"
                     "| Trait | A: trained on whole essays | B: trained on student-length pieces | Change |\n|---|---|---|---|")
        lines += [f"| {t} | {x:.3f} | {y:.3f} | {y - x:+.3f} |" for t, x, y in zip(TRAITS, a, b)]
        lines.append(f"| **Mean** | **{np.mean(a):.3f}** | **{np.mean(b):.3f}** | **{np.mean(b) - np.mean(a):+.3f}** |")
    path.write_text(f"""# Text model: training on student-length texts ({date.today().isoformat()})

Built by `text_length_experiment.py`. {n} Essays, 5-fold cross-validation over essays (all pieces of an essay in
the same fold). Macro F1 per trait, averaged over folds. Both recipes use the deployed feature set, block weights
and per-trait C; only the training texts differ. Students write about 320-600 words (4 answers of 80-150 words).
{chr(10).join(lines)}

Notes
* Pieces inherit their essay's labels; a piece carries less evidence than the whole essay, so scores on pieces are
  expected to be below the whole-essay figure in `report.md`.
* C was tuned for whole essays; tuning it for pieces could change B slightly.
* Switching the deployed model also needs `build_norms.py` (text part) and `build_text_background.py` re-run, since
  both describe the deployed model.
""", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--essays", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True, help="folder for the window embeddings (resumable)")
    ap.add_argument("--limit", type=int, help="use only the first N essays (quick trial)")
    ap.add_argument("--out", type=Path, default=HERE / "text_length_experiment.md")
    args = ap.parse_args()
    warnings.filterwarnings("ignore", category=UserWarning)

    from .. import text_trait
    model = text_trait.get_predictor().model
    df = read_essays(args.essays)
    if args.limit:
        df = df.head(args.limit)
    texts = df["TEXT"].astype(str).tolist()
    labels = {t: (df[ESSAYS_LABEL[t]].astype(str).str.lower() == "y").astype(int).to_numpy() for t in TRAITS}
    sbert_model = dict(model.features.transformer_list)["sbert"]._get_model()
    store = encode_windows(texts, sbert_model, args.cache)
    C = {t: model.classifiers[t].C for t in TRAITS}
    scores = experiment(texts, labels, model.features, C, store)
    pieces = {L: sum(len(piece_texts(t, k)) for t in texts) for L, k in PIECE_WINDOWS.items()}
    write_report(scores, len(texts), pieces, args.out)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
