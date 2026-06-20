# -*- coding: utf-8 -*-
"""ML-слой ScamGuard: загружает обученную модель и оценивает вероятность скама.
Модель учится через train_ml.py. Если файла модели нет — слой просто молчит."""
import os
try:
    import joblib
except Exception:
    joblib = None

MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scamguard_model.joblib")
_model = None


def _load():
    global _model
    if _model is None:
        if joblib and os.path.exists(MODEL):
            try:
                _model = joblib.load(MODEL)
            except Exception:
                _model = False
        else:
            _model = False
    return _model or None


def ml_proba(text):
    """Вероятность того, что сообщение — скам (0..1), или None если модель недоступна."""
    m = _load()
    if not m:
        return None
    try:
        classes = list(m.classes_)
        return float(m.predict_proba([str(text or "")])[0][classes.index("spam")])
    except Exception:
        return None


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for t in ["Hey, are we still on for lunch tomorrow?",
              "URGENT! You have WON a £1000 prize. Call 09061701461 to claim now!"]:
        p = ml_proba(t)
        print(f"{p*100:5.1f}% scam  |  {t[:50]}" if p is not None else "модель не загружена")
