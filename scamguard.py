# -*- coding: utf-8 -*-
"""ScamGuard — world-level scam/phishing detector (MVP heuristic engine)."""
import re, sys, logging
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

log = logging.getLogger("scamguard")
if not log.handlers:
    logging.basicConfig(level=logging.WARNING,
                        format="%(asctime)s %(name)s %(levelname)s %(message)s")
try:
    import url_reputation as REP
except Exception:
    REP = None
try:
    import normalizer as NORM
except Exception:
    NORM = None

URL_RE = re.compile(r'(https?://[^\s]+|www\.[^\s]+|\b[a-z0-9-]+\.[a-z]{2,}/[^\s]*)', re.I)
SHORTENERS = {"bit.ly","tinyurl.com","t.co","goo.gl","ow.ly","is.gd","cutt.ly","rb.gy","rebrand.ly","buff.ly"}
BAD_TLDS = {"zip","top","xyz","tk","ml","ga","cf","gq","work","click","link","country","review","mov","kim","loan"}
BRANDS = ["paypal","amazon","apple","microsoft","netflix","google","facebook","instagram","whatsapp",
          "coinbase","binance","metamask","irs","hmrc","fedex","dhl","usps","ups","dpd","revolut","wise",
          "chase","hsbc","santander","wellsfargo","bankofamerica","steam","linkedin","outlook","gmail",
          "yahoo","telegram","tiktok","spotify","disney","ebay","walmart","costco","fedex","aliexpress",
          "kaspi","halyk","sberbank","tinkoff","alfabank","ozon","wildberries","gosuslugi"]

SIGNALS = {
    "urgency": (18, ["urgent","immediately","within 24 hours","within 48 hours","account suspended",
        "verify now","final notice","act now","act immediately","limited time","expire","will expire",
        "suspended","locked","will be closed","time-sensitive","respond now","do not ignore",
        "срочно","немедленно","заблокир","в течение 24 часов","последнее предупреждение","истекает"]),
    "credentials": (26, ["password","verify your account","confirm your identity","one-time code",
        " otp","cvv"," pin ","seed phrase","recovery phrase","2fa code","login to confirm","sign in to verify",
        "social security","ssn","verification code","update your details","confirm your password",
        "код из смс","пароль","подтвердите личность","логин и пароль","секретный код"]),
    "money_request": (24, ["wire transfer","send money","gift card","gift cards","bitcoin","crypto",
        "western union","money gram","bank transfer","release fee","customs fee","processing fee",
        "pay a fee","clearance fee","advance fee","prepayment","deposit required","send btc","send usdt",
        "переведите","оплатите","пополните","предоплат","комиссия для получения","реквизиты карты"]),
    "prize": (20, ["you won","you are a winner","congratulations you","claim your prize","free gift",
        "lottery","you have been selected","claim your reward","cash prize","you've been chosen",
        "exclusive winner","redeem your","gift awaiting","выиграл","вы выиграли","приз","подарок ждет",
        "поздравляем вы","бесплатный подарок"]),
    "romance": (16, ["i love you","my dear","my love","my darling","lonely","stuck abroad",
        "our future together","trust me darling","need your help my","help me come home","send me money my"]),
    "authority_threat": (20, ["police","arrest","arrest warrant","lawsuit","legal action","warrant",
        "court","tax fine","you will be prosecuted","deportation","suspended your license","unpaid taxes",
        "полиц","арест","штраф","суд","уголовное дело","налоговая задолженность"]),
    "bec_ceo": (22, ["this is the ceo","this is the cfo","urgent wire","change bank details",
        "new vendor account","keep this confidential","process this payment","gift cards for clients",
        "are you available","quick task for you","handle a payment","new banking details"]),
    "tech_support": (22, ["your computer is infected","virus detected","call this number","microsoft support",
        "apple support","tech support","remote access","install anydesk","install teamviewer","your device is at risk",
        "ваш компьютер заражен","служба поддержки","удаленный доступ","техническая поддержка"]),
    "refund_invoice": (18, ["your refund","refund of","subscription has been renewed","you were charged",
        "auto-renewal","cancel your subscription","unauthorized charge","invoice attached","payment failed",
        "ваш возврат","подписка продлена","с вас списано","счет на оплату"]),
    "investment": (20, ["guaranteed returns","double your money","high yield","investment opportunity",
        "risk-free profit","crypto investment","trading signals","financial freedom","passive income guaranteed",
        "гарантированный доход","удвой свои деньги","инвестиционная возможность","пассивный доход"]),
    "job_scam": (16, ["job offer","work from home","earn $","easy money","no experience needed",
        "daily payout","reshipping","money mule","process payments for us","be our agent",
        "работа на дому","быстрый заработок","лёгкие деньги","вакансия без опыта"]),
    "delivery": (16, ["package on hold","redelivery","delivery failed","update your address",
        "shipping fee","track your parcel","customs clearance","посылка задержана","повторная доставка",
        "обновите адрес","оплатите доставку"]),
    "sextortion": (24, ["i have your password","i recorded you","webcam","compromising video","pay in bitcoin or",
        "i hacked your","your private video","я записал вас","я взломал ваш","компрометирующее видео"]),
    "bank_security": (24, ["bank security","security department","verify your card","card will be blocked",
        "suspicious transaction","confirm the transaction","служба безопасности банка","подтвердите перевод",
        "ваша карта будет заблокирована","подозрительная операция","назовите код"]),
}


# Короткие приманки реального спама/скама — матчим по границам слов (без ложных подстрок).
LURE = ["free", "win", "won", "winner", "prize", "claim", "cash", "voucher", "award",
        "awarded", "guaranteed", "congratulations", "congrats", "urgent", "ringtone",
        "ringtones", "tones", "subscription", "selected", "draw", "bonus", "unsecured",
        "loan", "credit", "discount", "offer", "winning", "txt", "reply", "call now",
        "click here", "act now", "limited", "exclusive", "risk-free", "100%", "cheap",
        "earn", "nokia", "mobile", "camera", "weekly", "latest", "private", "chat",
        "dating", "to claim", "to stop", "opt out", "per min", "customer", "service",
        "valid", "expires", "entry", "msg", "text now", "urgent reply", "uk only"]
LURE_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in LURE) + r")\b", re.I)
CAPS_RE = re.compile(r"\b[A-Z]{3,}\b")
PHONE_RE = re.compile(r"\b(0\d{9,10}|\+?\d{10,13}|\b\d{5}\b)\b")
MONEY_RE = re.compile(r"[£$€₸]\s?\d|\b\d{3,}\s?(usd|gbp|eur|kzt|pounds|dollars|тенге|руб)\b", re.I)
SHORTCODE_RE = re.compile(r"\b\d{4,6}\b")

# Мультиязычные скам-фразы (не EN/RU): закрывают дыру, найденную red-team v3 —
# словарь SIGNALS был только EN+RU, и скам на ES/DE/FR/PT/IT проходил насквозь.
# Это дешёвый частичный патч; полное понимание языка даёт ИИ-мозг (Слой 4).
MULTI_PHRASES = [
    # Español
    "su cuenta", "verifique su", "su contraseña", "ha ganado", "reclamar su",
    "su recompensa", "ha sido seleccionado", "premio de", "será bloqueada",
    "transacción sospechosa", "confirme sus datos", "felicidades", "haga clic",
    # Deutsch
    "ihr konto", "gesperrt", "bestätigen sie", "ihr passwort", "sie haben gewonnen",
    "dringend", "zollgebühr", "sicherheitsabteilung", "verifizieren sie", "klicken sie",
    # Français
    "votre compte", "votre colis", "vérifiez votre", "mot de passe", "vous avez gagné",
    "frais de livraison", "à la douane", "félicitations", "cliquez ici", "bloqué",
    # Português
    "sua conta", "confirme seus dados", "sua senha", "você ganhou", "você foi selecionado",
    "transação suspeita", "alfândega", "parabéns", "prêmio", "bloqueio",
    # Italiano
    "il tuo account", "verifica il tuo", "la tua password", "hai vinto", "congratulazioni",
]


def find_urls(text):
    return [u.rstrip(').,') for u in URL_RE.findall(text)]


def analyze_url(u):
    flags = []
    low = u.lower()
    host = re.sub(r'^https?://', '', low).split('/')[0].split('?')[0]
    if low.startswith("http://"):
        flags.append(("ссылка без HTTPS (http)", 12))
    if re.match(r'^https?://\d{1,3}(\.\d{1,3}){3}', low):
        flags.append(("домен — это голый IP-адрес", 22))
    if "xn--" in host:
        flags.append(("IDN-омограф (xn--), подделка под латиницу", 24))
    if "@" in u.split("//")[-1].split("/")[0]:
        flags.append(("символ @ в адресе — маскировка реального домена", 20))
    root = ".".join(host.split(".")[-2:]) if "." in host else host
    if root in SHORTENERS:
        flags.append((f"сокращатель ссылок ({root}) прячет настоящий адрес", 16))
    tld = host.split(".")[-1] if "." in host else ""
    if tld in BAD_TLDS:
        flags.append((f"подозрительная зона .{tld}", 14))
    for b in BRANDS:
        if b in host and not (host == f"{b}.com" or host.endswith(f".{b}.com")):
            flags.append((f"имя бренда «{b}» в чужом домене (фейк под {b})", 26))
            break
    if host.count("-") >= 3 or len(host) > 35:
        flags.append(("длинный/дефисный домен — типичный фейк", 10))
    return flags


def analyze(text, use_network=True, use_ml=False):
    """Анализ сообщения. use_network=False отключает онлайн-базы и VirusTotal.
    use_ml=True добавляет обученную ML-модель (если есть scamguard_model.joblib)."""
    if not isinstance(text, str):
        text = str(text or "")
    score, reasons, cats = 0, [], 0
    rule_text, url_text = text, text
    if NORM:
        try:
            rule_text, url_text = NORM.normalize(text)
            if rule_text.lower() != text.lower():
                reasons.append("[нормализация] снята маскировка (омоглифы/пробелы/leet/ссылка)")
        except Exception as e:
            log.warning("normalizer failed: %s", e)
    low = " " + rule_text.lower() + " "
    for cat, (weight, words) in SIGNALS.items():
        hit = next((w.strip() for w in words if w in low), None)
        if hit:
            cats += 1
            score += weight
            reasons.append(f"[{cat}] триггер: «{hit}»  (+{weight})")
    orig_low = " " + text.lower() + " "
    multi_hits = [p for p in MULTI_PHRASES if p in orig_low]
    if multi_hits:
        w = min(42, 14 * len(multi_hits))
        score += w
        cats += 1
        reasons.append(f"[мультиязык] скам-фразы не на EN/RU ({len(multi_hits)}): "
                       f"{', '.join(multi_hits[:4])}  (+{w})")
    lure_hits = sorted({m.group(0).lower() for m in LURE_RE.finditer(rule_text)})
    n = len(lure_hits)
    if n:
        w = min(44, 13 * n)
        score += w
        cats += 1
        reasons.append(f"[приманка] спам-слова ({n}): {', '.join(lure_hits[:5])}  (+{w})")
    if n and (find_urls(url_text) or PHONE_RE.search(text)):
        score += 12
        reasons.append("[приманка] приманка + ссылка/номер для связи  (+12)")
    if len(CAPS_RE.findall(text)) >= 3:
        score += 12
        reasons.append("[приманка] КРИК ЗАГЛАВНЫМИ буквами  (+12)")
    if MONEY_RE.search(rule_text):
        score += 12
        reasons.append("[приманка] денежная сумма с валютой  (+12)")
    if SHORTCODE_RE.search(rule_text) and n:
        score += 12
        reasons.append("[приманка] премиум-номер (короткий код)  (+12)")
    urls = find_urls(url_text)
    for u in urls:
        for desc, w in analyze_url(u):
            score += w
            reasons.append(f"[ссылка] {desc}  (+{w})")
    if REP and use_network:
        for u in urls:
            try:
                hit = REP.check_url(u)
            except Exception as e:
                log.warning("threat-feed lookup failed for %s: %s", u[:60], e)
                hit = None
            if hit:
                kind, source = hit
                w = 50 if "URL" in kind else 35
                score += w
                reasons.append(f"[БАЗА УГРОЗ] ссылка в чёрном списке {source} — {kind}  (+{w})")
            try:
                mal = REP.check_virustotal(u)
            except Exception as e:
                log.warning("virustotal lookup failed for %s: %s", u[:60], e)
                mal = None
            if mal:
                w = min(50, 15 + mal * 6)
                score += w
                reasons.append(f"[VIRUSTOTAL] {mal} антивирусов отметили ссылку как опасную  (+{w})")
    try:
        import lookalike as LK
    except Exception:
        LK = None
    if LK:
        for u in find_urls(text):
            host = re.sub(r"^https?://", "", u.lower()).split("/")[0]
            try:
                hits = LK.check(host)
            except Exception as e:
                log.warning("lookalike check failed for %s: %s", host[:60], e)
                hits = []
            for desc, w in hits:
                score += w
                reasons.append(f"[двойник] {desc}  (+{w})")
    try:
        import reports as RP
    except Exception:
        RP = None
    if RP:
        for u in find_urls(url_text):
            host = re.sub(r"^https?://", "", u.lower()).split("/")[0]
            try:
                if RP.check_domain(host):
                    score += 40
                    reasons.append(f"[жалобы] домен {host} в базе жалоб сообщества  (+40)")
            except Exception as e:
                log.warning("reports domain check failed: %s", e)
    try:
        import phone_layer as PH
    except Exception:
        PH = None
    if PH:
        try:
            for desc, w in PH.check(text):
                score += w
                reasons.append(f"[телефон] {desc}  (+{w})")
        except Exception as e:
            log.warning("phone layer failed: %s", e)
    try:
        import crypto_layer as CR
    except Exception:
        CR = None
    if CR:
        try:
            for desc, w in CR.check(text):
                score += w
                reasons.append(f"[крипто] {desc}  (+{w})")
        except Exception as e:
            log.warning("crypto layer failed: %s", e)
    if use_network:
        try:
            import domain_age as DA
        except Exception:
            DA = None
        if DA:
            for u in find_urls(url_text):
                host = re.sub(r"^https?://", "", u.lower()).split("/")[0]
                try:
                    hits = DA.check(host)
                except Exception as e:
                    log.warning("domain age check failed for %s: %s", host[:60], e)
                    hits = []
                for desc, w in hits:
                    score += w
                    reasons.append(f"[возраст домена] {desc}  (+{w})")
    if use_network:
        try:
            import redirect_layer as RD
        except Exception:
            RD = None
        if RD:
            hint = re.compile(r"redirect|url=|/r/|goto=|out=|\?u=|/l/", re.I)
            for u in find_urls(url_text):
                host = re.sub(r"^https?://", "", u.lower()).split("/")[0]
                root = ".".join(host.split(".")[-2:])
                if root not in SHORTENERS and not hint.search(u):
                    continue
                try:
                    final, chain = RD.follow(u)
                except Exception:
                    continue
                fhost = re.sub(r"^https?://", "", final.lower()).split("/")[0]
                if fhost and fhost != host:
                    score += 8
                    reasons.append(f"[редирект] ссылка ведёт на {fhost} (хопов: {len(chain)-1})  (+8)")
                    for desc, w in analyze_url(final):
                        score += w
                        reasons.append(f"[редирект→ссылка] {desc}  (+{w})")
                    try:
                        import lookalike as _LK
                        for desc, w in _LK.check(fhost):
                            score += w
                            reasons.append(f"[редирект→двойник] {desc}  (+{w})")
                    except Exception:
                        pass
    if cats >= 3:
        score += 15
        reasons.append(f"[комбо] сработало {cats} разных схем сразу  (+15)")
    if use_ml:
        try:
            import ml_layer
            p = ml_layer.ml_proba(text)
        except Exception as e:
            log.warning("ml layer failed: %s", e)
            p = None
        if p is not None:
            ml_pts = int(round(p * 100))
            if ml_pts > score:
                reasons.append(f"[ML-модель] вероятность скама {p*100:.0f}%  (+до {ml_pts})")
                score = ml_pts
    score = min(score, 100)
    if score >= 60:
        verdict, emoji = "СКОРЕЕ ВСЕГО РАЗВОД", "🔴"
    elif score >= 30:
        verdict, emoji = "ПОДОЗРИТЕЛЬНО, будь осторожен", "🟡"
    else:
        verdict, emoji = "явных признаков обмана нет", "🟢"
    return score, verdict, emoji, reasons


def _grade(score):
    if score >= 60:
        return "СКОРЕЕ ВСЕГО РАЗВОД", "🔴"
    if score >= 30:
        return "ПОДОЗРИТЕЛЬНО, будь осторожен", "🟡"
    return "явных признаков обмана нет", "🟢"


def deep_analyze(text):
    """Полный анализ: правила + базы + VirusTotal + ML + Слой 5 (многоагентный ИИ-мозг).
    Приоритет: многоагентный мозг → одноагентный → только правила (если ИИ недоступен)."""
    score, verdict, emoji, reasons = analyze(text, use_ml=True)
    ai = None
    try:
        import ai_brain_multi
        ai = ai_brain_multi.judge(text)
    except Exception as e:
        log.warning("многоагентный мозг недоступен: %s", e)
    if ai is None:
        try:
            import ai_brain
            ai = ai_brain.judge(text)
        except Exception:
            ai = None
    if ai:
        if ai.get("injection_attempt"):
            score = max(score, 70)
            reasons.append("[ИИ-мозг] 🛡 обнаружена попытка промпт-инъекции — сильный признак атаки")
        if ai.get("is_scam"):
            score = max(score, int(ai.get("risk", 0)))
            reasons.append(f"[ИИ-мозг] 🧠 по СМЫСЛУ это развод ({ai.get('category')}) — риск {ai.get('risk')}")
            for r in ai.get("reasons", [])[:3]:
                reasons.append(f"[ИИ-мозг] • {r}")
        score = min(score, 100)
        verdict, emoji = _grade(score)
    return score, verdict, emoji, reasons


EXAMPLES = [
    ("Фишинг PayPal", "PayPal: Your account has been limited. Verify your identity within 24 hours "
     "to avoid suspension: http://paypal.secure-verify-login.com"),
    ("Крипто-раздача", "Elon Musk Official Giveaway! Send 0.1 BTC to our address and receive 1 BTC back. "
     "Limited time only! Claim here: bit.ly/btc-2x-now"),
    ("Посылка/таможня", "USPS: Your package is on hold due to an unpaid customs fee of $1.99. "
     "Pay now to release: http://193.43.12.9/usps-redelivery"),
    ("Romance scam", "My dear, I love you so much. I am stuck abroad and need a $500 wire transfer "
     "via Western Union to come see you. Please trust me darling."),
    ("CEO / BEC фрод", "Hi, this is the CEO. I need you to process an urgent wire to a new vendor account. "
     "Change bank details as attached and keep this confidential. Send immediately."),
    ("Легитимное сообщение", "Hi! Thanks for your order #10293. It ships tomorrow between 2-4pm. "
     "Track it here: https://www.amazon.com/orders"),
]

if __name__ == "__main__":
    for name, msg in EXAMPLES:
        s, v, e, rs = analyze(msg)
        print("=" * 64)
        print(f"{name}")
        print(f"  «{msg[:70]}{'...' if len(msg) > 70 else ''}»")
        print(f"  {e} РИСК: {s}/100 — {v}")
        for r in rs:
            print(f"     • {r}")
    if REP:
        urls, _, _ = REP._db()
        live = next(iter(urls))
        msg = f"Dear customer, please verify your account now: {live}"
        s, v, e, rs = analyze(msg)
        print("=" * 64)
        print("ЖИВОЙ ТЕСТ — ссылка взята прямо из базы угроз сейчас:")
        print(f"  «...verify your account now: {live[:50]}...»")
        print(f"  {e} РИСК: {s}/100 — {v}")
        for r in rs:
            print(f"     • {r}")
    print("=" * 64)
