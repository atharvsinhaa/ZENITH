import pathlib
from functools import lru_cache

import joblib

MODEL_PATH = pathlib.Path(__file__).parent / "model" / "mood_classifier.joblib"


@lru_cache
def _model():
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


def predict(text: str) -> tuple[str | None, float]:
    """Return (mood, confidence). Mood is one of distressed / frustrated / positive / neutral."""
    m = _model()
    if m is None:
        return None, 0.0
    proba = m.predict_proba([text])[0]
    i = int(proba.argmax())
    return str(m.classes_[i]), float(proba[i])
