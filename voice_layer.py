# -*- coding: utf-8 -*-
"""Слой анализа звонков (vishing): речь → текст (ASR) → движок ScamGuard.
ASR-движок подключаемый (whisper). Без него работает «вторая половина» —
анализ уже расшифрованного текста звонка."""
import logging
log = logging.getLogger("scamguard.voice")
_model = None


def _get_model():
    global _model
    if _model is None:
        try:
            import whisper
            _model = whisper.load_model("base")
        except Exception as e:
            log.warning("ASR-движок недоступен (%s). Установи: pip install openai-whisper", e)
            _model = False
    return _model or None


def transcribe(audio_path):
    """Речь → текст, или None если ASR недоступен."""
    m = _get_model()
    if not m:
        return None
    try:
        return m.transcribe(audio_path).get("text", "").strip()
    except Exception as e:
        log.warning("ASR failed: %s", e)
        return None


def analyze_transcript(text, use_ml=True):
    """Анализ уже расшифрованного текста звонка через ScamGuard."""
    import scamguard as S
    score, verdict, emoji, reasons = S.analyze(text, use_network=False, use_ml=use_ml)
    return {"text": text, "score": score, "verdict": verdict, "emoji": emoji, "reasons": reasons}


def analyze_call(audio_path, use_ml=True):
    """Аудио звонка → расшифровка → анализ. Нужен ASR-движок."""
    text = transcribe(audio_path)
    if text is None:
        return None
    return analyze_transcript(text, use_ml=use_ml)


SAMPLE_VISHING = ("Hello, this is the bank security department. We detected a "
                  "suspicious transaction on your card. To cancel it, please "
                  "confirm the verification code we just sent you, otherwise your "
                  "card will be blocked immediately.")

if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    have_asr = _get_model() is not None
    print(f">> ASR-движок (whisper): {'есть' if have_asr else 'НЕТ — анализирую готовый транскрипт'}\n")
    res = analyze_transcript(SAMPLE_VISHING)
    print(f"Транскрипт звонка:\n  «{res['text']}»\n")
    print(f"{res['emoji']} РИСК: {res['score']}/100 — {res['verdict']}")
    for r in res["reasons"]:
        print("   •", r)
    if not have_asr:
        print("\n(Чтобы анализировать живой звук: pip install openai-whisper + ffmpeg)")
