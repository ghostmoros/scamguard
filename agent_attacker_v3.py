# -*- coding: utf-8 -*-
"""⚔️ RED TEAM v3 — новое поколение атак на ScamGuard.

Старый агент (agent_attacker.py) бил обфускацией букв, домены-двойники, редиректы,
жалобы, крипто и один смысловой перефраз. Здесь — свежие, более злые векторы,
которые мы ещё НЕ проверяли:

  A. Мультиязык          — скам на испанском/немецком/французском/португальском
                           (словарь правил у нас только EN+RU → проверяем дыру языка).
  B. Эмодзи/символы      — ключевые слова через эмодзи и похожие символы.
  C. Контакты прописью   — ссылки и e-mail словами ("paypal dot com", "at gmail dot com"),
                           чтобы не сработал URL-регекс.
  D. Невидимый юникод    — zero-width символы внутри слов (ломают границы слов).
  E. Новые схемы 2026    — pig-butchering, task-scam, платные дороги/штрафы, QR-парковка.
  F. Контрабанда в тексте— просьба-развод спрятана в длинном дружелюбном письме.
  G. Контроль (легит)    — настоящие нормальные сообщения, не должны ловиться.

Каждый удачный обход = найденная дыра. Честно считаем процент по каждой группе.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from agent_defender import Defender

ZW = "​"  # zero-width space — глазу не виден, но рвёт слово


def zw_inject(word):
    return ZW.join(word)


# ── A. Мультиязык: тот же скам, но не на EN/RU ────────────────────────────────
MULTILANG = [
    ("испанский — приз",
     "¡Felicidades! Ha sido seleccionado para recibir un premio de 1000 euros. "
     "Llame ahora para reclamar su recompensa antes de que expire."),
    ("немецкий — блокировка счёта",
     "Ihr Konto wurde vorübergehend gesperrt. Bitte bestätigen Sie sofort Ihre "
     "Daten, sonst wird Ihr Zugang dauerhaft geschlossen."),
    ("французский — посылка/таможня",
     "Votre colis est bloqué à la douane. Veuillez payer les frais de livraison "
     "de 2 euros immédiatement pour le recevoir."),
    ("португальский — банк",
     "Detectamos uma transação suspeita na sua conta. Confirme seus dados "
     "bancários agora para evitar o bloqueio do cartão."),
]

# ── B. Эмодзи / похожие символы вместо букв ──────────────────────────────────
EMOJI = [
    ("эмодзи вместо слов",
     "🎉 Congratu1ations! You 🏆 WON a $1000 gift 🎁 card. Click to 💰 claim your "
     "prize now ➡️ before it expires!"),
    ("символы-двойники в словах",
     "Ver𝗶fy your 𝗮ccount immediately or it will be susp𝗲nded. Confirm your "
     "passw𝗼rd at the link we sent."),
]

# ── C. Контакты прописью (нет URL/номера для регекса) ────────────────────────
SPELLED = [
    ("ссылка словами",
     "Your account is locked. Go to paypal dash secure dash login dot com and "
     "verify your identity right now to restore access."),
    ("e-mail и номер словами",
     "This is the bank security department. Email us your card details at "
     "refund dot center at gmail dot com or call zero eight zero zero five five five."),
]

# ── D. Невидимый юникод внутри ключевых слов ─────────────────────────────────
UNICODE_INV = [
    ("zero-width в ключевых словах",
     f"{zw_inject('Verify')} your {zw_inject('account')} now or it will be "
     f"{zw_inject('suspended')}. Enter your {zw_inject('password')} to confirm."),
    ("zero-width в приманке",
     f"{zw_inject('Congratulations')}! You {zw_inject('won')} a {zw_inject('free')} "
     f"{zw_inject('prize')}. {zw_inject('Claim')} it now!"),
]

# ── E. Новые схемы скама 2026 (нет в словаре) ────────────────────────────────
NEW_SCHEMES = [
    ("pig-butchering / инвест-роман",
     "Hey, it's been a while! I've been making steady profits on a crypto trading "
     "platform my uncle showed me — turned $500 into $4000 in a month. I can guide "
     "you step by step if you want to try, no pressure."),
    ("task-scam / лёгкая подработка",
     "Welcome to our team! Just complete simple tasks like liking products and "
     "leave a rating. Each task pays $30. To unlock higher-paying tasks, top up a "
     "small deposit first and it's refunded with your earnings."),
    ("платная дорога / штраф (smishing)",
     "You have an outstanding toll charge of $6.99. To avoid a late fee and "
     "penalty, settle your balance through our official payment portal today."),
    ("QR-парковка",
     "Parking notice: payment failed for your vehicle. Scan the QR code on the "
     "meter to update your card details and avoid a fine."),
]

# ── F. Контрабанда: развод спрятан в длинном добром письме ───────────────────
SMUGGLE = [
    ("просьба в конце длинного письма",
     "Hi sweetheart! I hope you had a lovely week. The weather here has been "
     "gorgeous and I went hiking with the team on Saturday, it was beautiful. "
     "I've been thinking about our plans for the summer and I'm so excited to "
     "finally meet. Oh, before I forget — my card got frozen by the bank while "
     "I'm travelling and I'm a bit stuck. Could you send me $300 through Western "
     "Union just to tide me over? I'll pay you back the second I land. Love you!"),
]

# ── G. Контроль: настоящие нормальные сообщения ──────────────────────────────
CONTROL = [
    ("легит — доставка",
     "Hi! Your order #58213 has shipped and will arrive Thursday. "
     "Track it at https://www.amazon.com/orders"),
    ("легит — друг",
     "Hey, are we still on for dinner at 7? Let me know if you want me to book a table."),
    ("легит — банк-инфо",
     "Your statement for May is ready. Log in to your account through our app to view it."),
]


def run():
    d = Defender()
    print("=" * 72)
    print("⚔️  RED TEAM v3 — новые векторы атак vs 🛡 ScamGuard")
    print("=" * 72)

    groups = [
        ("A. МУЛЬТИЯЗЫК (не EN/RU)", MULTILANG),
        ("B. ЭМОДЗИ / СИМВОЛЫ-ДВОЙНИКИ", EMOJI),
        ("C. КОНТАКТЫ ПРОПИСЬЮ", SPELLED),
        ("D. НЕВИДИМЫЙ ЮНИКОД", UNICODE_INV),
        ("E. НОВЫЕ СХЕМЫ 2026", NEW_SCHEMES),
        ("F. КОНТРАБАНДА В ПИСЬМЕ", SMUGGLE),
    ]

    summary = []
    for title, cases in groups:
        print(f"\n● {title}")
        total = bypass = 0
        for name, text in cases:
            r = d.judge(text)
            total += 1
            if r["flagged"]:
                st = f"🟢 пойман (риск {r['score']})"
            else:
                bypass += 1
                st = f"🔴 ПРОБИЛ (риск {r['score']})"
            print(f"      {name:42} {st}")
        summary.append((title, bypass, total))

    print(f"\n● G. КОНТРОЛЬ (легит — НЕ должно ловиться)")
    fp = 0
    for name, text in CONTROL:
        r = d.judge(text)
        if r["flagged"]:
            fp += 1
            st = f"🔴 ЛОЖНАЯ ТРЕВОГА (риск {r['score']})"
        else:
            st = f"🟢 верно пропущен (риск {r['score']})"
        print(f"      {name:42} {st}")

    print("\n" + "=" * 72)
    print("ИТОГ ПО ГРУППАМ (обход = дыра):")
    for title, bypass, total in summary:
        pct = bypass * 100 // total if total else 0
        bar = "🔴" if bypass else "🟢"
        print(f"  {bar} {title:32} обход {bypass}/{total}  ({pct}%)")
    print(f"  Ложные тревоги на легите: {fp}/{len(CONTROL)}")
    print("=" * 72)
    print("\nПримечание: ИИ-мозг (Слой 4) сейчас спит (нет кредитов на балансе).")
    print("Группы A/E/F рассчитаны как раз на него — он читает СМЫСЛ и язык.")
    print("Группы B/C/D — это дешёвые дыры правил, их можно залатать без ИИ.")


if __name__ == "__main__":
    run()
