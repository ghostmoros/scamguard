# -*- coding: utf-8 -*-
"""Слой «что делать»: по найденным признакам даёт пользователю конкретное
безопасное действие. Это decision support — статьи 2026 в один голос: людям
нужен не только вердикт, но и совет, что делать дальше."""


def advise(score, reasons):
    blob = " ".join(reasons).lower()
    tips = []

    def add(cond, tip):
        if cond and tip not in tips:
            tips.append(tip)

    if 30 <= score < 60:
        tips.append("Будь осторожен и перепроверь через официальный канал, прежде чем что-то делать.")
    elif score >= 60:
        tips.append("Не отвечай, не переходи по ссылкам и ничего не плати.")

    add("credentials" in blob or "bank_security" in blob or "код" in blob or "verification code" in blob,
        "Никогда не сообщай пароли и коды из СМС. Положи трубку и сам набери банк по номеру с карты.")
    add("двойник" in blob or "[ссылка]" in blob or "редирект" in blob or "база угроз" in blob or "virustotal" in blob,
        "Не переходи по ссылке. Открой сайт вручную, набрав адрес сам.")
    add("телефон" in blob,
        "Не перезванивай по этому номеру.")
    add("romance" in blob,
        "Никогда не переводи деньги тем, кого не видел(а) вживую.")
    add("bec_ceo" in blob,
        "Проверь запрос лично или по другому каналу — позвони человеку напрямую.")
    add("money_request" in blob or "prize" in blob or "приманка" in blob,
        "Никаких предоплат и «комиссий» за выигрыш или посылку — это развод.")
    add("tech_support" in blob,
        "Не устанавливай удалённый доступ. Банк и Microsoft/Apple не звонят первыми.")
    add("seed phrase" in blob or "recovery phrase" in blob or "crypto" in blob or "крипто" in blob,
        "Никогда не вводи seed-фразу кошелька — её не просит никто легитимный.")
    add("жалобы" in blob,
        "Этот контакт уже отметили как мошеннический другие люди.")

    if score < 30 and not tips:
        tips.append("Явных признаков обмана нет, но всё равно не теряй бдительности.")
    return tips


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    import scamguard as S
    cases = [
        ("Служба банка", "This is the bank security department, confirm the code we sent or your card will be blocked."),
        ("Фишинг-ссылка", "Verify your account now: http://paypa1.com/login"),
        ("Romance", "My dear, I love you, I'm stuck abroad, please send me money to come home."),
        ("Приз+номер", "Congratulations! You won a FREE prize, call 09061701461 to claim now!"),
        ("ЛЕГИТ", "Your order ships tomorrow: https://www.amazon.com/orders"),
    ]
    for name, msg in cases:
        s, v, e, rs = S.analyze(msg, use_network=False, use_ml=True)
        print(f"\n● {name}: {e} {s}/100")
        for t in advise(s, rs):
            print("   💬", t)
