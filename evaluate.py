# -*- coding: utf-8 -*-
"""Честная оценка точности ScamGuard на реальном публичном датасете.
Датасет: SMS Spam Collection (5572 размеченных сообщения, ham/spam) — открытые данные UCI.
Считаем по правилам офлайн (use_network=False), порог тревоги = 30."""
import os, sys, urllib.request
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import scamguard as S

DATA_URL = "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sms_dataset.tsv")
THRESHOLD = 30


def load():
    if not os.path.exists(CACHE):
        print(">> Скачиваю датасет SMS Spam Collection...", flush=True)
        data = urllib.request.urlopen(DATA_URL, timeout=30).read().decode("utf-8", "ignore")
        with open(CACHE, "w", encoding="utf-8") as f:
            f.write(data)
    rows = []
    with open(CACHE, encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 1)
            if len(parts) == 2 and parts[0] in ("ham", "spam"):
                rows.append((parts[0], parts[1]))
    return rows


def main():
    rows = load()
    print(f">> Загружено сообщений: {len(rows)}", flush=True)
    tp = fp = tn = fn = 0
    for label, msg in rows:
        score, *_ = S.analyze(msg, use_network=False)
        flagged = score >= THRESHOLD
        is_scam = (label == "spam")
        if is_scam and flagged:
            tp += 1
        elif is_scam and not flagged:
            fn += 1
        elif not is_scam and flagged:
            fp += 1
        else:
            tn += 1
    spam = tp + fn
    ham = fp + tn
    recall = tp / spam * 100 if spam else 0
    precision = tp / (tp + fp) * 100 if (tp + fp) else 0
    fpr = fp / ham * 100 if ham else 0
    acc = (tp + tn) / len(rows) * 100
    f1 = 2 * tp / (2 * tp + fp + fn) * 100 if (2 * tp + fp + fn) else 0
    print("=" * 60)
    print("ЧЕСТНЫЕ ЦИФРЫ ScamGuard (правила, офлайн, порог 30)")
    print("=" * 60)
    print(f"  Развод (spam): {spam}   |   Чистые (ham): {ham}")
    print("-" * 60)
    print(f"  Поймано разводов (recall):     {recall:5.1f}%  ({tp}/{spam})")
    print(f"  Точность вердикта (precision): {precision:5.1f}%")
    print(f"  Ложные тревоги (на чистых):    {fpr:5.1f}%  ({fp}/{ham})")
    print(f"  F1-score:                      {f1:5.1f}%")
    print(f"  Общая точность (accuracy):     {acc:5.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()
