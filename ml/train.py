"""Train ZENITH's mood classifier on GoEmotions (Demszky et al., 2020).

The 27 GoEmotions emotions + neutral are grouped into 4 moods that the
chat uses to adapt its tone. Crisis detection is NOT done by this model;
it is a separate, rule-based safety check in the backend.
"""
import json
import pathlib

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import FeatureUnion, Pipeline

HERE = pathlib.Path(__file__).parent
DATA = HERE / "data"
OUT = HERE.parent / "backend" / "app" / "model"

EMOTIONS = (DATA / "emotions.txt").read_text().split()
GROUPS = {
    "distressed": {"sadness", "grief", "fear", "nervousness", "remorse", "disappointment", "embarrassment"},
    "frustrated": {"anger", "annoyance", "disgust", "disapproval"},
    "positive": {"admiration", "amusement", "approval", "caring", "desire", "excitement",
                 "gratitude", "joy", "love", "optimism", "pride", "relief"},
    "neutral": {"neutral", "confusion", "curiosity", "realization", "surprise"},
}
TO_GROUP = {e: g for g, es in GROUPS.items() for e in es}


def load(split: str) -> pd.DataFrame:
    df = pd.read_csv(DATA / f"{split}.tsv", sep="\t", header=None, names=["text", "labels", "id"])
    df["moods"] = df["labels"].map(lambda s: {TO_GROUP[EMOTIONS[int(i)]] for i in str(s).split(",")})
    # keep comments whose emotions all fall in one mood, so each example has one clear label
    df = df[df["moods"].map(len) == 1].copy()
    df["mood"] = df["moods"].map(lambda s: next(iter(s)))
    return df[["text", "mood"]]


def build() -> Pipeline:
    features = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, strip_accents="unicode")),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True)),
    ])
    clf = LogisticRegression(max_iter=2000, C=4.0, class_weight="balanced")
    return Pipeline([("features", features), ("clf", clf)])


def main() -> dict:
    train, dev, test = load("train"), load("dev"), load("test")
    model = build().fit(pd.concat([train.text, dev.text]), pd.concat([train.mood, dev.mood]))
    pred = model.predict(test.text)
    labels = sorted(GROUPS)
    metrics = {
        "dataset": "GoEmotions (Demszky et al., 2020), single-mood comments",
        "train_size": int(len(train) + len(dev)),
        "test_size": int(len(test)),
        "accuracy": round(float(accuracy_score(test.mood, pred)), 4),
        "macro_f1": round(float(f1_score(test.mood, pred, average="macro")), 4),
        "labels": labels,
        "confusion_matrix": confusion_matrix(test.mood, pred, labels=labels).tolist(),
        "report": classification_report(test.mood, pred, digits=3, output_dict=True),
        "class_balance_test": test.mood.value_counts().to_dict(),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, OUT / "mood_classifier.joblib", compress=3)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    m = main()
    print(json.dumps({k: m[k] for k in ("train_size", "test_size", "accuracy", "macro_f1", "class_balance_test")}, indent=2))
    print(classification_report(*[np.array([])] * 2) if False else "")
    for lbl in m["labels"]:
        r = m["report"][lbl]
        print(f"{lbl:11s} precision {r['precision']:.3f} recall {r['recall']:.3f} f1 {r['f1-score']:.3f}")
