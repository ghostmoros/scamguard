# -*- coding: utf-8 -*-
"""Слой возраста домена (RDAP, без API-ключа). Свежезарегистрированный домен —
почти всегда фишинг. Старый домен бренда — наоборот, признак легитимности."""
import re, json, logging, datetime, urllib.request

log = logging.getLogger("scamguard.domain_age")
_cache = {}


def _registrable(host):
    h = re.sub(r"^https?://", "", host.lower()).split("/")[0].split(":")[0]
    if h.startswith("www."):
        h = h[4:]
    parts = h.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else h


def age_days(host):
    """Возраст домена в днях, или None если не удалось узнать."""
    dom = _registrable(host)
    if not dom or "." not in dom or re.match(r"^\d+\.\d+$", dom):
        return None
    if dom in _cache:
        return _cache[dom]
    age = None
    try:
        req = urllib.request.Request("https://rdap.org/domain/" + dom,
                                     headers={"User-Agent": "ScamGuard/1.0"})
        data = json.load(urllib.request.urlopen(req, timeout=15))
        for ev in data.get("events", []):
            if ev.get("eventAction") == "registration":
                d = ev["eventDate"][:10]
                reg = datetime.datetime.strptime(d, "%Y-%m-%d")
                age = (datetime.datetime.utcnow() - reg).days
                break
    except Exception as e:
        log.warning("RDAP lookup failed for %s: %s", dom, e)
    _cache[dom] = age
    return age


def check(host):
    """Возвращает (описание, вес) если домен подозрительно молодой, иначе []."""
    a = age_days(host)
    if a is None:
        return []
    if a < 30:
        return [(f"домену всего {a} дн. — свежая регистрация (типичный фишинг)", 30)]
    if a < 90:
        return [(f"домену {a} дн. — молодой домен, осторожно", 18)]
    if a < 365:
        return [(f"домену {a} дн. — меньше года", 8)]
    return []


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for h in ["google.com", "amazon.com"]:
        print(f"{h:20} возраст {age_days(h)} дн. -> {check(h) or 'ок (старый)'}")
