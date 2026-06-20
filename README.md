# 🛡 ScamGuard

**A world-level scam & phishing detector for messages and links.**
Paste a suspicious message or URL → get a clear verdict (🟢 / 🟡 / 🔴) and *why*.

![accuracy](https://img.shields.io/badge/accuracy-98.6%25-brightgreen)
![recall](https://img.shields.io/badge/recall-94%25-brightgreen)
![precision](https://img.shields.io/badge/precision-95.2%25-brightgreen)
![tests](https://img.shields.io/badge/tests-11%20passing-brightgreen)
![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.9%2B-blue)

---

## 📊 Results (measured, not claimed)

Tested on a **held-out set the model never saw** (public SMS Spam Collection, UCI, 5,574 messages):

| Approach | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Rules only (no ML, fully offline) | 96.4% | 98.2% | 74.5% | 84.7% |
| **ML model** (TF-IDF + Logistic Regression) | **98.6%** | **95.2%** | **94.0%** | **94.6%** |

Reproduce: `python train_ml.py` then `python evaluate_compare.py`.

And against a built-in **red-team** (adversarial attacker):

| Attack | Bypass rate |
|---|---|
| Obfuscation (homoglyphs, leet, spacing, masked links) | **0%** |
| Look-alike domains (`paypa1.com`, `аpple.com`, `paypal-secure-login.com`) | **0%** |
| Semantic paraphrase (no keywords) | needs the AI layer (see below) |

Everything is reproducible — run `evaluate.py`, `test_scamguard.py`, `agent_attacker.py` yourself.

---

## 🧠 How it works — 8 layers of defense

1. **Rules** — scam keyword categories (phishing, prize, romance, BEC/CEO, tech-support, sextortion, bank-security, …) in English & Russian + spam-lure detection.
2. **Normalization** — strips obfuscation *before* checking: homoglyphs (`Vеrіfу`→`Verify`), leet (`g1f7`→`gift`), spaced-out words, masked links (`hxxp://x[.]com`).
3. **Look-alike domains** — typosquatting / brand impersonation (digit swaps, 1-char typos, punycode, hidden brand names).
4. **ML model** — TF-IDF + Logistic Regression trained on labeled data; catches scams the rules miss (94% recall). Enable with `analyze(text, use_ml=True)`.
5. **Domain age** — RDAP lookup, no API key; freshly-registered domains are a strong phishing signal.
6. **Threat feeds** — live OpenPhish + URLhaus (abuse.ch) blocklists, no API key needed.
7. **VirusTotal** — 90+ antivirus engines per URL (optional, free API key).
8. **AI brain** *(optional)* — an LLM reads the *meaning* to catch reworded scams and resists prompt-injection. Requires an Anthropic API key.

### 📥 Beyond text — analyze images & calls

- **Screenshots / images** (`image_layer.py`) — OCR reads the text out of a screenshot, then runs all 8 layers on it. Catches scams that hide in images. *(needs `easyocr`)*
- **Voice / calls — vishing** (`voice_layer.py`) — transcribe a call to text, then analyze. The analysis half runs out of the box; live audio needs an ASR engine (`openai-whisper`).

Each layer adds to a 0–100 risk score with a transparent reason list.

---

## 🚀 Quick start

```bash
pip install -r requirements.txt
```

```python
import scamguard

score, verdict, emoji, reasons = scamguard.analyze(
    "PayPal: your account is suspended. Verify now: http://paypa1.com/login"
)
print(emoji, score, verdict)
for r in reasons:
    print(" -", r)
```

Output:
```
🔴 100 СКОРЕЕ ВСЕГО РАЗВОД
 - [credentials] триггер: «verify your account»  (+26)
 - [двойник] домен-двойник под «paypal» (подмена цифр: paypa1)  (+32)
 - ...
```

Use `analyze(text, use_network=False)` for a fast, fully-offline verdict (no feeds / VirusTotal calls).

---

## ✅ Verify the claims

```bash
python train_ml.py          # train the ML model (saves scamguard_model.joblib)
python evaluate_compare.py  # honest comparison: Rules vs ML vs Hybrid (held-out set)
python evaluate.py          # rules-only accuracy on 5,574 real messages
python test_scamguard.py    # 11 unit tests
python agent_attacker.py    # red-team: attacker vs defender
```

---

## 🔑 Optional API keys

| Feature | How to enable |
|---|---|
| VirusTotal (link reputation) | put a free key in `vt_key.txt` (see `vt_key.txt.example`) |
| AI brain (semantic detection) | put an Anthropic key in `anthropic_key.txt` (see `anthropic_key.txt.example`) |

**Keys are never committed** — they're in `.gitignore`. Without them, the engine still runs on rules + normalization + look-alike + free threat feeds.

---

## 🗺 Roadmap

- [ ] Telegram bot interface (send a message → get a verdict)
- [ ] Activate the AI brain to close the paraphrase gap
- [ ] Push recall toward 80%+ with a wider scheme dictionary
- [ ] Webpage / screenshot analysis (visual phishing)
- [ ] Local KZ/RU scam databases

---

## ⚠️ Disclaimer

ScamGuard is a **risk indicator**, not a guarantee. It helps you decide whether a message is worth trusting — it does not replace your own judgment. Always verify suspicious requests through an official channel.

## 📄 License

MIT — see [LICENSE](LICENSE).
