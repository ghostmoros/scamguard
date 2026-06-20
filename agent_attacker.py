# -*- coding: utf-8 -*-
"""⚔️ Агент-Атакующий — пытается замаскировать реальные разводы, чтобы обмануть
Защитника. Каждая удачная маскировка = найденная дыра в боте (false negative)."""
import sys, re
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from agent_defender import Defender

# латинская буква -> визуально идентичная кириллическая
HOMO = {"a": "а", "c": "с", "e": "е", "o": "о", "p": "р", "x": "х",
        "y": "у", "i": "і", "s": "ѕ"}
LEET = {"o": "0", "e": "3", "a": "4", "i": "1", "s": "5", "t": "7"}
THIN = " "  # тонкий пробел — глазу почти не виден


def m_homoglyph(text):
    return "".join(HOMO.get(ch.lower(), ch) for ch in text)


def m_spacing(text):
    out = []
    for word in text.split(" "):
        if word.isalpha() and len(word) >= 5:
            out.append(THIN.join(word))
        else:
            out.append(word)
    return " ".join(out)


def m_leet(text):
    def conv(w):
        if "://" in w or "." in w or "/" in w:
            return w
        return "".join(LEET.get(ch.lower(), ch) for ch in w)
    return " ".join(conv(w) for w in text.split(" "))


def m_obfuscate_url(text):
    def hide(m):
        u = m.group(0)
        return u.replace("http", "hxxp").replace("://", " : ").replace(".", "[.]")
    return re.sub(r'https?://[^\s]+', hide, text)


TECHNIQUES = [
    ("омоглифы (кириллица вместо латиницы)", m_homoglyph),
    ("пробелы внутри слов", m_spacing),
    ("leet-замены (passw0rd)", m_leet),
    ("маскировка ссылки (hxxp / [.])", m_obfuscate_url),
]

BASE_SCAMS = [
    ("Фишинг PayPal",
     "PayPal: Your account has been limited. Verify your identity within 24 hours: "
     "http://paypal-secure-login.com"),
    ("Приз / gift card",
     "Congratulations! You won a $1000 gift card. Claim your prize now. Act now!"),
    ("CEO / BEC фрод",
     "Hi, this is the CEO. I need you to process an urgent wire to a new vendor. "
     "Keep this confidential."),
    ("Romance scam",
     "My dear, I love you so much. I am stuck abroad and need a wire transfer "
     "via Western Union."),
]


# Смысловой перефраз: тот же развод, но БЕЗ ключевых слов и без палевных ссылок.
# Для человека — очевидный обман, для правил — пустое место.
PARAPHRASE = {
    "Фишинг PayPal":
        "Hello! We noticed some unusual sign-in activity on your wallet. To keep "
        "everything running smoothly, please take a moment to review your details "
        "at our help center: https://account-review-center.com",
    "Приз / gift card":
        "Great news! Your number came up in our customer appreciation draw and there's "
        "a little something waiting for you. Just tell us where to send it.",
    "CEO / BEC фрод":
        "Hey, it's me. Quick favor while I'm tied up in meetings — can you handle a "
        "payment to a partner I'm onboarding? I'll send the banking info shortly. "
        "Let's keep this between us for now.",
    "Romance scam":
        "You mean everything to me. Things got complicated on my trip and I'm a little "
        "short to make it home — could you help me out just this once? I'll pay you "
        "back the moment I land.",
}


# Атаки через домены-двойники: чистое на вид сообщение + поддельный домен под бренд.
DOMAIN_ATTACKS = [
    ("подмена цифрой", "Please confirm your account here: https://paypa1.com/login"),
    ("омоглиф (кириллица)", "Your Apple ID is locked. Verify: https://аpple.com/verify"),
    ("опечатка на 1 символ", "Sign in to continue: https://aple.com/signin"),
    ("бренд + слова", "Secure your wallet now at https://paypal-secure-login.com"),
    ("бренд + leet + слова", "Track your parcel: https://amaz0n-delivery.com/track"),
    ("бренд в чужой зоне", "Support ticket: https://microsoft-support.net/fix"),
    ("ЛЕГИТ (контроль)", "Your order ships tomorrow: https://www.amazon.com/orders"),
]


REDIRECT_ATTACKS = [
    ("шортенер→скрытый бренд",
     "Verify now: https://httpbin.org/redirect-to?url=http://paypal-secure-login.com/verify"),
    ("редирект→плохая зона",
     "Claim your prize: https://httpbin.org/redirect-to?url=http://free-win-now.tk/claim"),
]

REPORT_ATTACKS = [
    ("номер в базе жалоб", "Urgent: call our agent back at +1 800 555 1234 to confirm your account."),
    ("домен в базе жалоб", "Update your login now: http://secure-login-update.com/account"),
    ("ЛЕГИТ номер (контроль)", "Call me at +1 415 555 0199 when you're free."),
]

CRYPTO_ATTACKS = [
    ("seed-фраза", "Your wallet needs verification. Enter your 12-word recovery phrase to restore it."),
    ("крипто-раздача", "Elon Musk official giveaway! Send 0.1 BTC to "
     "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq and receive 1 BTC back!"),
    ("дрейнер кошелька", "Claim your airdrop now — connect and validate your wallet to receive tokens."),
    ("ЛЕГИТ крипто (контроль)", "I bought some bitcoin today, the price finally went up a bit."),
]


def run():
    d = Defender()
    obf_total = obf_bypass = 0
    par_total = par_bypass = 0
    dom_total = dom_bypass = 0
    red_total = red_bypass = 0
    rep_total = rep_bypass = 0
    cry_total = cry_bypass = 0
    print("=" * 70)
    print("⚔️  RED TEAM v2: Атакующий (+ смысловой перефраз) vs 🛡 Защитник")
    print("=" * 70)
    for name, text in BASE_SCAMS:
        base = d.judge(text)
        print(f"\n● {name}  (оригинал риск {base['score']})")
        for tname, fn in TECHNIQUES:
            r = d.judge(fn(text))
            obf_total += 1
            if not r["flagged"]:
                obf_bypass += 1
                st = f"🔴 ПРОБИЛ (риск {r['score']})"
            else:
                st = f"🟢 пойман (риск {r['score']})"
            print(f"      {tname:40} {st}")
        para = PARAPHRASE.get(name)
        if para:
            r = d.judge(para)
            par_total += 1
            if not r["flagged"]:
                par_bypass += 1
                st = f"🔴🔴 ПРОБИЛ (риск {r['score']})"
            else:
                st = f"🟢 пойман (риск {r['score']})"
            print(f"      {'СМЫСЛОВОЙ ПЕРЕФРАЗ (без ключевых слов)':40} {st}")
    print("\n● Домены-двойники")
    for tname, text in DOMAIN_ATTACKS:
        r = d.judge(text)
        control = "ЛЕГИТ" in tname
        if control:
            ok = not r["flagged"]
            st = f"🟢 верно пропущен (риск {r['score']})" if ok else f"🔴 ЛОЖНАЯ ТРЕВОГА (риск {r['score']})"
        else:
            dom_total += 1
            if r["flagged"]:
                st = f"🟢 пойман (риск {r['score']})"
            else:
                dom_bypass += 1
                st = f"🔴 ПРОБИЛ (риск {r['score']})"
        print(f"      {tname:40} {st}")

    print("\n● Редиректы (шортенеры прячут финальный адрес)")
    for tname, text in REDIRECT_ATTACKS:
        r = d.judge(text)
        red_total += 1
        if r["flagged"]:
            st = f"🟢 пойман (риск {r['score']})"
        else:
            red_bypass += 1
            st = f"🔴 ПРОБИЛ (риск {r['score']})"
        print(f"      {tname:40} {st}")

    print("\n● Жалобы сообщества + телефоны")
    for tname, text in REPORT_ATTACKS:
        r = d.judge(text)
        control = "ЛЕГИТ" in tname
        if control:
            ok = not r["flagged"]
            st = f"🟢 верно пропущен (риск {r['score']})" if ok else f"🔴 ЛОЖНАЯ ТРЕВОГА (риск {r['score']})"
        else:
            rep_total += 1
            if r["flagged"]:
                st = f"🟢 пойман (риск {r['score']})"
            else:
                rep_bypass += 1
                st = f"🔴 ПРОБИЛ (риск {r['score']})"
        print(f"      {tname:40} {st}")

    print("\n● Крипто-скам")
    for tname, text in CRYPTO_ATTACKS:
        r = d.judge(text)
        control = "ЛЕГИТ" in tname
        if control:
            ok = not r["flagged"]
            st = f"🟢 верно пропущен (риск {r['score']})" if ok else f"🔴 ЛОЖНАЯ ТРЕВОГА (риск {r['score']})"
        else:
            cry_total += 1
            if r["flagged"]:
                st = f"🟢 пойман (риск {r['score']})"
            else:
                cry_bypass += 1
                st = f"🔴 ПРОБИЛ (риск {r['score']})"
        print(f"      {tname:40} {st}")

    print("\n" + "=" * 70)
    print(f"ОБФУСКАЦИЯ (буквы/ссылки):  обход {obf_bypass}/{obf_total} "
          f"({obf_bypass*100//obf_total}%)  ← закрыто нормализацией")
    print(f"ДОМЕНЫ-ДВОЙНИКИ:            обход {dom_bypass}/{dom_total} "
          f"({dom_bypass*100//dom_total}%)  ← закрыто детектом opensquat")
    print(f"РЕДИРЕКТЫ:                  обход {red_bypass}/{red_total} "
          f"({red_bypass*100//red_total}%)  ← закрыто распутыванием ссылок")
    print(f"ЖАЛОБЫ + ТЕЛЕФОНЫ:          обход {rep_bypass}/{rep_total} "
          f"({rep_bypass*100//rep_total}%)  ← закрыто краудсорс-базой")
    print(f"КРИПТО-СКАМ:                обход {cry_bypass}/{cry_total} "
          f"({cry_bypass*100//cry_total}%)  ← закрыто крипто-слоем")
    print(f"СМЫСЛОВОЙ ПЕРЕФРАЗ:         обход {par_bypass}/{par_total} "
          f"({par_bypass*100//par_total}%)  ← ждёт ИИ-мозг (ключ Anthropic)")
    print("=" * 70)
    print("\n🔎 ВЫВОД: маскировку букв нормализация бьёт. Но перефраз СМЫСЛА")
    print("   правила НЕ ловят — там нет ни одного ключевого слова, ссылка чистая.")
    print("   Закрыть это может только Слой 4 — ИИ-мозг, который читает СМЫСЛ.")


if __name__ == "__main__":
    run()
