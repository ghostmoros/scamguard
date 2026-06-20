# -*- coding: utf-8 -*-
"""Слой анализа картинок/скриншотов: OCR извлекает текст из картинки, дальше
текст проходит через обычный движок ScamGuard. Нужен OCR-движок (easyocr)."""
import logging
log = logging.getLogger("scamguard.image")
_reader = None


def _get_reader():
    global _reader
    if _reader is None:
        try:
            import easyocr
            _reader = easyocr.Reader(["en", "ru"], gpu=False, verbose=False)
        except Exception as e:
            log.warning("OCR-движок недоступен (%s). Установи: pip install easyocr", e)
            _reader = False
    return _reader or None


def extract_text(image_path):
    """Достаёт текст из картинки, или None если OCR недоступен."""
    r = _get_reader()
    if not r:
        return None
    try:
        return " ".join(r.readtext(image_path, detail=0, paragraph=True))
    except Exception as e:
        log.warning("OCR failed: %s", e)
        return None


def analyze_image(image_path, use_ml=True):
    """OCR картинку → прогнать текст через ScamGuard. Возвращает dict или None."""
    text = extract_text(image_path)
    if text is None:
        return None
    import scamguard as S
    score, verdict, emoji, reasons = S.analyze(text, use_network=False, use_ml=use_ml)
    return {"text": text, "score": score, "verdict": verdict, "emoji": emoji, "reasons": reasons}


def _make_sample(path):
    """Генерит тестовый скриншот скам-сообщения (для демо)."""
    from PIL import Image, ImageDraw, ImageFont
    lines = ["WINNER! You have been selected to",
             "receive a FREE $1000 Amazon gift card.",
             "Claim your prize now, urgent! Verify",
             "your details here: http://amaz0n-win.com"]
    img = Image.new("RGB", (560, 220), "white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 24)
    except Exception:
        font = ImageFont.load_default()
    y = 20
    for ln in lines:
        d.text((20, y), ln, fill="black", font=font)
        y += 45
    img.save(path)
    return path


if __name__ == "__main__":
    import sys, os
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sample_scam.png")
    _make_sample(p)
    print(">> Сгенерён тестовый скриншот скама. Запускаю OCR + анализ...", flush=True)
    res = analyze_image(p)
    if res is None:
        print("OCR недоступен — поставь: pip install easyocr")
    else:
        print(f"\nРаспознанный текст:\n  «{res['text']}»\n")
        print(f"{res['emoji']} РИСК: {res['score']}/100 — {res['verdict']}")
        for r in res["reasons"]:
            print("   •", r)
