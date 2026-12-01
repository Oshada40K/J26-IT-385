"""Exact SHAP explanations for the text trait model, linked back to the student's own answers.

Each trait has a logistic regression on the feature union [tfidf | sbert | psy]. For a linear model
with an independent (interventional) background, the SHAP value of feature i is exactly

    phi_i = w_i * (x_i - E[x_i])          (log-odds; Lundberg & Lee 2017, linear models)

and  E[f] + sum(phi) = the model's log-odds  (efficiency). This is what shap.LinearExplainer computes
(tests/component02_personality/test_explain.py checks the two agree), but in closed form, so it
adds no noticeable time to a request. E[x] is the mean over the Essays texts (text_background.npz).

Raw dimensions are not readable (proposal 1.2), so the values are aggregated:
    words   - TF-IDF words/phrases. Words that occur in the student's text are traced to the answer(s)
              they occur in; the rest is the effect of usual words the student did NOT use.
    meaning - all Sentence-BERT dimensions together: the overall meaning of the writing.
    style   - the named psycholinguistic features (pronouns, emotion words, sentence length ...).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from . import TRAITS

BACKGROUND_PATH = Path(__file__).resolve().parents[1] / "config" / "text_background.npz"

STYLE_LABELS = {
    "log_word_count": "Amount written", "mean_word_length": "Word length", "mean_sentence_length": "Sentence length",
    "type_token_ratio": "Variety of words", "long_word_ratio": "Long words", "exclamation_rate": "Exclamation marks",
    "question_rate": "Questions", "i_words_ratio": "Talking about yourself (I, me, my)",
    "we_words_ratio": "Talking about the group (we, us, our)", "you_words_ratio": "Addressing others (you, your)",
    "social_ratio": "Words about people (team, friends, group)", "posemo_ratio": "Positive emotion words",
    "negemo_ratio": "Negative emotion words (stress, worry, upset)", "tentative_ratio": "Tentative words (maybe, perhaps)",
    "certainty_ratio": "Certain words (always, definitely)", "negation_ratio": "Negations (not, never, don't)",
    "achievement_ratio": "Achievement words (goal, plan, finish)", "cognitive_ratio": "Thinking words (think, because, understand)",
    "openness_topics_ratio": "Ideas and culture words (art, books, theory)", "swear_ratio": "Swear words",
    "articles_ratio": "Articles (a, an, the)",
}


@lru_cache(maxsize=1)
def load_background(path: Path = BACKGROUND_PATH) -> np.ndarray:
    data = np.load(path, allow_pickle=False)
    return data["mean"].astype(np.float64), tuple(data["feature_names"].tolist())


def _blocks(model) -> dict[str, slice]:
    out, start = {}, 0
    for name, block in model.features.transformer_list:
        size = len(block.get_feature_names_out())
        out[name] = slice(start, start + size)
        start += size
    return out


def shap_values(model, X, background: np.ndarray) -> dict[str, tuple[np.ndarray, float]]:
    """Per trait: (phi for every feature, base log-odds E[f]) for ONE transformed text X (1 x D)."""
    x = np.asarray(X.todense() if hasattr(X, "todense") else X, dtype=np.float64).ravel()
    out = {}
    for t in TRAITS:
        clf = model.classifiers[t]
        w = clf.coef_.ravel()
        out[t] = (w * (x - background), float(clf.intercept_[0] + w @ background))
    return out


def explain(model, X, answers: list[str], top: int = 5) -> dict:
    """Readable SHAP explanation per trait for one student. ``answers`` are the texts that were joined."""
    background, names = load_background()
    feature_names = model.feature_names()
    if len(feature_names) != len(names) or feature_names[0] != names[0] or feature_names[-1] != names[-1]:
        raise RuntimeError("text_background.npz does not match the text model. "
                           "Rebuild it with calibration/build_text_background.py.")
    blocks = _blocks(model)
    x = np.asarray(X.todense() if hasattr(X, "todense") else X).ravel()
    tfidf = dict(model.features.transformer_list)["tfidf"]
    analyse = tfidf.vec_.build_analyzer()
    # Which answer each present word/phrase comes from (n-grams counted per answer).
    per_answer = [dict.fromkeys(analyse(a), 0) for a in answers]
    for counts, a in zip(per_answer, answers):
        for gram in analyse(a):
            counts[gram] += 1
    words = feature_names[blocks["tfidf"]]
    present = [i for i in np.flatnonzero(x[blocks["tfidf"]])]

    result = {}
    for t, (phi, base) in shap_values(model, X, background).items():
        p_tfidf, p_sbert, p_psy = phi[blocks["tfidf"]], phi[blocks["sbert"]], phi[blocks["psy"]]
        used = float(sum(p_tfidf[i] for i in present))
        answer_effect = [0.0] * len(answers)
        answer_words: list[list[tuple[str, float]]] = [[] for _ in answers]
        for i in present:
            gram = words[i].removeprefix("tfidf__")
            hits = [(k, c[gram]) for k, c in enumerate(per_answer) if c.get(gram)]
            total = sum(c for _, c in hits) or 1
            for k, c in hits:                        # a word used in two answers is shared between them
                share = float(p_tfidf[i]) * c / total
                answer_effect[k] += share
                answer_words[k].append((gram, share))
        style_names = [n.removeprefix("psy__") for n in feature_names[blocks["psy"]]]
        style = sorted(zip(style_names, p_psy.tolist()), key=lambda kv: -abs(kv[1]))[:top]
        result[t] = {
            "base_log_odds": round(base, 4),
            "log_odds": round(base + float(phi.sum()), 4),
            "groups": {"words_used": round(used, 4), "words_not_used": round(float(p_tfidf.sum()) - used, 4),
                       "meaning": round(float(p_sbert.sum()), 4), "style": round(float(p_psy.sum()), 4)},
            "answers": [{"index": k, "effect": round(answer_effect[k], 4),
                         "words": [{"word": w, "effect": round(e, 4)}
                                   for w, e in sorted(answer_words[k], key=lambda kv: -abs(kv[1]))[:top]]}
                        for k in range(len(answers))],
            "style": [{"feature": n, "label": STYLE_LABELS.get(n, n), "effect": round(e, 4)} for n, e in style],
        }
    return result
