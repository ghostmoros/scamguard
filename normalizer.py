# -*- coding: utf-8 -*-
"""Слой нормализации — снимает маскировку до проверки правилами.
Лечит: омоглифы (кириллица в латинских словах), невидимые/буквенные пробелы,
leet-замены, замаскированные ссылки (hxxp, [.], ' : ')."""
import re

CYR2LAT = {"а": "a", "с": "c", "е": "e", "о": "o", "р": "p", "х": "x", "у": "y",
           "і": "i", "ѕ": "s", "к": "k", "м": "m", "т": "t", "н": "h", "в": "b",
           "ј": "j", "ԁ": "d", "ѵ": "v"}
LEET2A = {"0": "o", "3": "e", "4": "a", "1": "i", "5": "s", "7": "t", "@": "a", "$": "s"}
INVISIBLE = ["​", "‌", "‍", "﻿", " ", " ", " ", " "]


def _has_latin(w):
    return any("a" <= c.lower() <= "z" for c in w)


def _has_cyr(w):
    return any(c in CYR2LAT or ("Ѐ" <= c <= "ӿ") for c in w)


def fix_homoglyphs(text):
    out = []
    for w in re.split(r"(\s+)", text):
        if _has_latin(w) and _has_cyr(w):          # смешанный шрифт = подделка
            w = "".join(CYR2LAT.get(c, c) for c in w)
        out.append(w)
    return "".join(out)


def strip_invisible(text):
    for ch in INVISIBLE:
        text = text.replace(ch, "")
    return text


def collapse_letter_spacing(text):
    def join(m):
        return m.group(0).replace(" ", "")
    return re.sub(r"(?<!\S)(?:[^\W\d_] ){3,}[^\W\d_](?!\S)", join, text)


def deleet(text):
    return "".join(LEET2A.get(c, c) if not c.isalpha() else c for c in text)


def deobfuscate_urls(text):
    t = re.sub(r"hxxp", "http", text, flags=re.I)
    t = t.replace("[.]", ".").replace("(.)", ".")
    t = re.sub(r"\(dot\)|\[dot\]", ".", t, flags=re.I)
    t = t.replace(" : ", "://")
    return t


def normalize(text):
    """Возвращает (текст_для_правил, текст_для_ссылок)."""
    base = collapse_letter_spacing(fix_homoglyphs(strip_invisible(text)))
    return deleet(base), deobfuscate_urls(base)


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for s in ["Vеrіfу your ассоunt", "u r g e n t", "g1f7 c4rd", "hxxp://pay[.]com"]:
        print(repr(s), "->", repr(normalize(s)[0]), "|", repr(normalize(s)[1]))
