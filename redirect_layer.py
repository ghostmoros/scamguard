# -*- coding: utf-8 -*-
"""Слой распутывания редиректов: идёт по цепочке (шортенеры, redirect-ссылки)
до финального URL, чтобы движок проверил настоящий адрес, а не маскировку."""
import logging, urllib.request, urllib.parse, urllib.error
log = logging.getLogger("scamguard.redirect")
_cache = {}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # не следуем автоматически — ловим Location сами


def follow(url, max_hops=4, timeout=6):
    """Идёт по редиректам. Возвращает (финальный_url, список_переходов)."""
    if not url.lower().startswith("http"):
        url = "http://" + url
    if url in _cache:
        return _cache[url]
    chain, cur = [url], url
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        for _ in range(max_hops):
            req = urllib.request.Request(cur, headers={"User-Agent": "Mozilla/5.0 ScamGuard"})
            try:
                opener.open(req, timeout=timeout)
                break  # 2xx — это финал
            except urllib.error.HTTPError as e:
                if e.code in (301, 302, 303, 307, 308):
                    loc = e.headers.get("Location")
                    if not loc:
                        break
                    cur = urllib.parse.urljoin(cur, loc)
                    chain.append(cur)
                else:
                    break
    except Exception as e:
        log.warning("redirect follow stopped for %s: %s", url[:60], e)
    _cache[url] = (cur, chain)
    return cur, chain


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    test = "https://httpbin.org/redirect-to?url=http://paypa1.com/login"
    final, chain = follow(test)
    print("Старт: ", test)
    print("Финал: ", final)
    print("Цепочка:", " -> ".join(chain))
