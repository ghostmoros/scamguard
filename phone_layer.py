# -*- coding: utf-8 -*-
"""Слой репутации телефонных номеров: вытаскивает номера из текста и проверяет
по базе жалоб + эвристике премиум-номеров (платные звонки = частый скам-вектор)."""
import re, logging
log = logging.getLogger("scamguard.phone")

NUM_RE = re.compile(r"\+?\d[\d\-\s().]{6,}\d")
PREMIUM = ("0900", "0906", "0909", "0871", "0872", "1900")


def check(text):
    flags = []
    try:
        import reports as RP
    except Exception:
        RP = None
    seen = set()
    for m in NUM_RE.finditer(text or ""):
        raw = m.group(0).strip()
        d = re.sub(r"\D", "", raw)
        if not (7 <= len(d) <= 15) or d in seen:
            continue
        seen.add(d)
        if RP and RP.check_phone(d):
            flags.append((f"номер {raw} в базе жалоб сообщества", 32))
        elif any(d.startswith(p) for p in PREMIUM):
            flags.append((f"премиум-номер {raw} (платный звонок — частый скам)", 16))
    return flags


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for t in ["Call me at +1 415 555 0199 when you're free",
              "URGENT! Claim your prize, call 09061701461 now!"]:
        print(t[:45], "->", check(t) or "чисто")
