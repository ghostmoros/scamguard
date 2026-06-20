# -*- coding: utf-8 -*-
"""Краудсорс-база жалоб: люди репортят скам-домены/номера/фразы → движок сверяет.
Растёт сама (сетевой эффект). Хранится в scam_reports.json."""
import os, re, json, logging
log = logging.getLogger("scamguard.reports")
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scam_reports.json")
_db = None


def _load():
    global _db
    if _db is None:
        try:
            with open(FILE, encoding="utf-8") as f:
                _db = json.load(f)
        except Exception:
            _db = {}
        for k in ("domains", "phones", "texts"):
            _db.setdefault(k, [])
    return _db


def _save():
    try:
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(_db, f, ensure_ascii=False, indent=2)
    except Exception as e:
        log.warning("reports save failed: %s", e)


def norm_phone(s):
    d = re.sub(r"\D", "", s or "")
    return d[-11:] if len(d) >= 7 else ""


def _root(host):
    h = re.sub(r"^https?://", "", (host or "").lower()).split("/")[0].split(":")[0]
    return h[4:] if h.startswith("www.") else h


def report(kind, value):
    """Добавить жалобу. kind: domain | phone | text."""
    db = _load()
    if kind == "phone":
        value = norm_phone(value)
    elif kind == "domain":
        value = _root(value)
    else:
        value = (value or "").lower().strip()
    key = {"phone": "phones", "domain": "domains", "text": "texts"}.get(kind)
    if key and value and value not in db[key]:
        db[key].append(value)
        _save()
        return True
    return False


def check_domain(host):
    db = _load()
    h = _root(host)
    return any(h == d or h.endswith("." + d) for d in db["domains"])


def check_phone(number):
    db = _load()
    n = norm_phone(number)
    if not n:
        return False
    tail = n[-9:]
    return any(norm_phone(p)[-9:] == tail for p in db["phones"] if norm_phone(p))


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) >= 4 and sys.argv[1] == "add":
        ok = report(sys.argv[2], " ".join(sys.argv[3:]))
        print("добавлено" if ok else "уже есть / ошибка")
    else:
        db = _load()
        print(f"База жалоб: {len(db['domains'])} доменов, {len(db['phones'])} номеров, "
              f"{len(db['texts'])} фраз")
        print("Добавить:  python reports.py add domain bad-site.com")
        print("           python reports.py add phone +1 800 555 1234")
