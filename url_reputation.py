# -*- coding: utf-8 -*-
"""Проверка ссылок по реальным базам угроз. Живые keyless-фиды: OpenPhish, URLhaus.
Опционально VirusTotal / Google Safe Browsing — если задан API-ключ в переменных окружения."""
import os, re, time, urllib.request, logging

log = logging.getLogger("scamguard.reputation")
CACHE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_TTL = 3600  # обновляем фиды раз в час
FEEDS = {
    "OpenPhish": "https://openphish.com/feed.txt",
    "URLhaus": "https://urlhaus.abuse.ch/downloads/text_recent/",
}


def _cache_path(name):
    return os.path.join(CACHE_DIR, f"_feed_{name}.txt")


def _load_feed(name, url):
    p = _cache_path(name)
    fresh = os.path.exists(p) and (time.time() - os.path.getmtime(p) < CACHE_TTL)
    if not fresh:
        try:
            data = urllib.request.urlopen(url, timeout=25).read().decode("utf-8", "ignore")
            with open(p, "w", encoding="utf-8") as f:
                f.write(data)
        except Exception as e:
            log.warning("feed %s unreachable (%s) — using cached copy if available", name, e)
    if os.path.exists(p):
        with open(p, encoding="utf-8", errors="ignore") as f:
            data = f.read()
    else:
        data = ""
    return [x.strip() for x in data.splitlines() if x.strip() and not x.startswith("#")]


def _host(u):
    h = re.sub(r"^https?://", "", u.lower()).split("/")[0].split("?")[0]
    return h[4:] if h.startswith("www.") else h


_DB = None


def _db():
    global _DB
    if _DB is None:
        urls, hosts, src = set(), set(), {}
        for name, url in FEEDS.items():
            for line in _load_feed(name, url):
                urls.add(line.rstrip("/"))
                h = _host(line)
                hosts.add(h)
                src.setdefault(h, name)
        _DB = (urls, hosts, src)
    return _DB


def check_url(u):
    """Возвращает (тип, источник) если ссылка в базе угроз, иначе None."""
    urls, hosts, src = _db()
    uu = u.rstrip("/")
    if uu in urls or "http://" + uu in urls or "https://" + uu in urls:
        return ("точное совпадение URL", src.get(_host(u), "feed"))
    h = _host(u)
    if h in hosts:
        return ("совпадение по домену", src.get(h, "feed"))
    return None


def get_vt_key(key=None):
    """Ключ берём: явный аргумент → переменная окружения → файл vt_key.txt рядом."""
    if key:
        return key
    k = os.environ.get("SCAMGUARD_VT_KEY")
    if k:
        return k
    p = os.path.join(CACHE_DIR, "vt_key.txt")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return f.read().strip()
    return None


def check_virustotal(u, key=None):
    """Проверка по VirusTotal. Возвращает число антивирусов, отметивших ссылку опасной."""
    key = get_vt_key(key)
    if not key:
        return None
    try:
        import requests, base64
        uid = base64.urlsafe_b64encode(u.encode()).decode().strip("=")
        r = requests.get(f"https://www.virustotal.com/api/v3/urls/{uid}",
                         headers={"x-apikey": key}, timeout=20)
        if r.status_code == 200:
            s = r.json()["data"]["attributes"]["last_analysis_stats"]
            return s.get("malicious", 0) + s.get("suspicious", 0)
    except Exception:
        pass
    return None


if __name__ == "__main__":
    urls, hosts, _ = _db()
    print(f"Базы загружены: {len(urls)} вредоносных URL, {len(hosts)} доменов")
