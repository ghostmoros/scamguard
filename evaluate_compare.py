# -*- coding: utf-8 -*-
"""Честное сравнение: Правила vs ML vs Гибрид (правила+ML) на одной отложенной выборке."""
import os, sys, urllib.request
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from sklearn.model_selection import train_test_split
import scamguard as S
import ml_layer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "_sms_dataset.tsv")
DATA_URL = "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv"


def load():
    if not os.path.exists(DATA):
        open(DATA, "w", encoding="utf-8").write(
            urllib.request.urlopen(DATA_URL, timeout=30).read().decode("utf-8", "ignore"))
    X, y = [], []
    for line in open(DATA, encoding="utf-8", errors="ignore"):
        p = line.rstrip("\n").split("\t", 1)
        if len(p) == 2 and p[0] in ("ham", "spam"):
            y.append(p[0]); X.append(p[1])
    return X, y


def metrics(flags, labels):
    tp = sum(1 for f, l in zip(flags, labels) if f and l == "spam")
    fp = sum(1 for f, l in zip(flags, labels) if f and l == "ham")
    fn = sum(1 for f, l in zip(flags, labels) if not f and l == "spam")
    tn = sum(1 for f, l in zip(flags, labels) if not f and l == "ham")
    acc = (tp + tn) / len(labels) * 100
    prec = tp / (tp + fp) * 100 if (tp + fp) else 0
    rec = tp / (tp + fn) * 100 if (tp + fn) else 0
    f1 = 2 * tp / (2 * tp + fp + fn) * 100 if (2 * tp + fp + fn) else 0
    return acc, prec, rec, f1


def main():
    X, y = load()
    _, Xte, _, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    rules = [S.analyze(m, use_network=False, use_ml=False)[0] >= 30 for m in Xte]
    ml = [(ml_layer.ml_proba(m) or 0) >= 0.5 for m in Xte]
    hybrid = [S.analyze(m, use_network=False, use_ml=True)[0] >= 30 for m in Xte]
    print("=" * 60)
    print(f"СРАВНЕНИЕ на отложенной выборке ({len(Xte)} сообщений)")
    print("=" * 60)
    print(f"{'Подход':<12}{'Acc':>8}{'Prec':>8}{'Recall':>9}{'F1':>8}")
    print("-" * 60)
    for name, flags in [("Правила", rules), ("ML", ml), ("Гибрид", hybrid)]:
        a, p, r, f = metrics(flags, yte)
        print(f"{name:<12}{a:7.1f}%{p:7.1f}%{r:8.1f}%{f:7.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()
