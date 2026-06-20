# -*- coding: utf-8 -*-
"""Детект доменов-двойников (по мотивам opensquat): подмена цифр, омоглифы/punycode,
опечатки на 1 символ под известный бренд."""
import re

BRANDS = ["paypal", "amazon", "apple", "microsoft", "google", "netflix", "facebook",
          "instagram", "whatsapp", "coinbase", "binance", "metamask", "kaspi", "halyk",
          "sberbank", "tinkoff", "fedex", "dhl", "usps", "steam", "linkedin", "outlook",
          "gmail", "yahoo", "chase", "hsbc", "revolut", "wise", "telegram"]
LEET = {"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "|": "l"}


def _label(host):
    h = host.lower().split("/")[0].split(":")[0]
    if h.startswith("www."):
        h = h[4:]
    parts = h.split(".")
    return (parts[-2] if len(parts) >= 2 else parts[0]), h


def _deleet(s):
    return "".join(LEET.get(c, c) for c in s)


def _lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def check(host):
    flags = []
    label, full = _label(host)
    if "xn--" in full or any(ord(c) > 127 for c in full):
        flags.append(("домен с обманными символами (омоглиф / punycode)", 30))

    def official(b):
        return full == f"{b}.com" or full.endswith(f".{b}.com") or \
               full == b or full.endswith(f".{b}")

    norm = _deleet(label)
    for b in BRANDS:
        if official(b):
            return flags  # настоящий домен бренда — дальше не проверяем
    for b in BRANDS:
        if norm == b and label != b:
            flags.append((f"домен-двойник под «{b}» (подмена цифр: {label})", 32))
            return flags
        if len(b) >= 5 and _lev(label, b) == 1:
            flags.append((f"домен почти как «{b}» (опечатка на 1 символ: {label})", 30))
            return flags
    deleet_full = _deleet(full)
    for b in BRANDS:
        if len(b) >= 5 and b in deleet_full:
            flags.append((f"имя бренда «{b}» спрятано в чужом домене ({full})", 30))
            return flags
    return flags


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for h in ["paypa1.com", "аpple.com", "paypai.com", "amazоn.com",
              "paypal.com", "google.com", "account-review-center.com"]:
        print(h, "->", check(h) or "чисто")
