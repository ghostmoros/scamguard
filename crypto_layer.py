# -*- coding: utf-8 -*-
"""Слой крипто-скама: seed-фразы, фейк-раздачи ('отправь BTC — получи больше'),
кошельки-дрейнеры ('подключи/проверь кошелёк'), крипто-адреса в скам-контексте."""
import re, logging
log = logging.getLogger("scamguard.crypto")

ADDR_RE = re.compile(
    r"\b(bc1[a-z0-9]{20,60}|0x[a-fA-F0-9]{40}|[13][a-km-zA-HJ-NP-Z1-9]{25,34}|T[1-9A-HJ-NP-Za-km-z]{33})\b")
SEED_RE = re.compile(
    r"\b(seed[\s-]?phrase|recovery[\s-]?phrase|private[\s-]?key|mnemonic|"
    r"12[\s-]?word|24[\s-]?word|seed[\s-]?фраз\w*|секретн\w*\s+фраз\w*|приватн\w*\s+ключ)", re.I)
GIVEAWAY_RE = re.compile(
    r"\b(giveaway|air\s?drop|double your|2x your|send\b.{0,25}\b(btc|eth|bnb|usdt|sol)\b.{0,25}\b"
    r"(receive|get|back|return|double)|elon|musk)\b", re.I)
DRAINER_RE = re.compile(
    r"\b(connect|validate|verify|sync|restore|migrate)\s+(your\s+)?wallet", re.I)
CRYPTO_HINT = re.compile(
    r"\b(btc|bitcoin|eth|ethereum|usdt|tether|bnb|sol|crypto|wallet|metamask|"
    r"binance|coinbase|airdrop|nft|кошел|крипт)", re.I)


def check(text):
    t = text or ""
    flags = []
    if SEED_RE.search(t):
        flags.append(("просят seed/recovery-фразу или приватный ключ — это ВСЕГДА развод", 34))
    if DRAINER_RE.search(t) and CRYPTO_HINT.search(t):
        flags.append(("просят «подключить/проверить кошелёк» — схема дрейнера", 28))
    if GIVEAWAY_RE.search(t) and CRYPTO_HINT.search(t):
        flags.append(("крипто-раздача «отправь и получи больше» — классический развод", 28))
    addr = ADDR_RE.search(t)
    if addr and (GIVEAWAY_RE.search(t) or DRAINER_RE.search(t) or re.search(r"\bsend\b", t, re.I)):
        flags.append((f"крипто-кошелёк для перевода в скам-контексте ({addr.group(0)[:12]}…)", 22))
    return flags


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for t in ["I bought some bitcoin today, the price finally went up.",
              "Enter your 12-word recovery phrase to restore your wallet.",
              "Elon giveaway! Send 0.1 BTC to bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq and get 1 BTC back!"]:
        print(t[:50], "->", check(t) or "чисто")
