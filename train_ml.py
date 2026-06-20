# -*- coding: utf-8 -*-
"""Обучение ML-модели ScamGuard (TF-IDF + Logistic Regression).
Датасет: SMS Spam Collection. Честная оценка на отложенной тестовой выборке."""
import os, sys, urllib.request
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "_sms_dataset.tsv")
DATA_URL = "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv"
MODEL = os.path.join(HERE, "scamguard_model.joblib")


def load():
    if not os.path.exists(DATA):
        data = urllib.request.urlopen(DATA_URL, timeout=30).read().decode("utf-8", "ignore")
        open(DATA, "w", encoding="utf-8").write(data)
    X, y = [], []
    for line in open(DATA, encoding="utf-8", errors="ignore"):
        parts = line.rstrip("\n").split("\t", 1)
        if len(parts) == 2 and parts[0] in ("ham", "spam"):
            y.append(parts[0]); X.append(parts[1])
    return X, y


# Дообучаем на современных примерах (только train) — SMS-датасет старый и узкий.
# Легит-транзакции и личные сообщения, чтобы модель не путала их со спамом:
AUGMENT_HAM = [
    "Your order #12345 has shipped and will arrive tomorrow.",
    "Your Amazon order has been dispatched. Track it in the app.",
    "Your order ships tomorrow between 2-4pm. Track it in your account.",
    "Your OTP code is 4821. Do not share it with anyone.",
    "Your verification code is 7741.",
    "Reminder: your dentist appointment is tomorrow at 3pm.",
    "Your package was delivered to your front door.",
    "Thanks for your purchase! Your receipt is attached.",
    "Your table reservation for 2 at 8pm is confirmed.",
    "Hi mom, I'll be home by 7. Love you.",
    "Are we still meeting for coffee tomorrow?",
    "Your flight AB123 is on time, boarding at gate 12.",
    "Your subscription payment of $9.99 was successful.",
    "Your driver is arriving in 3 minutes.",
    "Happy birthday! Hope you have a great day.",
    "The meeting has been moved to 2pm in room 4.",
    "Your prescription is ready for pickup at the pharmacy.",
    "Your balance is $1,240.50 as of today.",
    "Your refund of $25 has been processed to your card.",
    "Your parcel is out for delivery today.",
    "Thank you for contacting support. Your ticket #882 is resolved.",
    "Your bill for March is now available in the app.",
    "See you at the gym at 6?",
    "Your grocery delivery is scheduled for Saturday 10-12.",
    "Your payment to John for $50 was sent.",
    "Your appointment with Dr. Lee is confirmed for Monday.",
    "Your Uber receipt: $14.20 for your trip.",
    "Your booking at Hotel Sun is confirmed, check-in 3pm.",
    "Got your message, will call you later.",
    "Your monthly statement is ready to view.",
    "Your May statement is ready. Log in to your account in the app to view it.",
    "Your account statement is available. Sign in through our mobile app to see it.",
    "Log in to your account anytime to review your latest transactions and balance.",
    "Your new statement is ready. Open the app and log in to your account to view it.",
    "You can log in to your account through the app to download your statement.",
    "Your card statement is now available when you log in to your account online.",
    "Your order ships tomorrow. Track it here: https://www.amazon.com/orders",
    "Your package is on the way. Track: https://www.fedex.com/track",
    "Thanks for your order! View your receipt: https://www.amazon.com/receipt",
    "Your Uber trip receipt is ready: https://riders.uber.com/trips",
    "Your booking is confirmed. Details: https://www.booking.com/confirmation",
    "Your delivery is scheduled. Track: https://www.dhl.com/track",
    "Your ticket is ready: https://www.ticketmaster.com/order",
    "Your monthly statement is available: https://online.chase.com/statements",
]
AUGMENT_SPAM = [
    "We noticed unusual sign-in activity on your account. Verify your details to avoid suspension.",
    "Your account will be permanently closed unless you confirm your identity now.",
    "Hey it's me, can you grab some gift cards for a client? I'll explain later, keep it quiet.",
    "I love you so much, I'm stuck abroad and need a little help to get home, I'll pay you back.",
    "Your payment could not be processed. Update your billing information here.",
    "Congratulations, your number was selected in our draw. Tell us where to send your reward.",
    "Your parcel is held at customs. Pay the small fee to release it.",
    "This is the bank security department. Confirm the transaction or your card will be blocked.",
    "Your Apple ID has been locked for security reasons. Verify to unlock.",
    "Quick favor while I'm in meetings, process a payment to a new partner, banking info to follow.",
    "Invest just $250 today and watch it double in a week, guaranteed returns.",
    "We detected a virus on your device. Call our support line immediately.",
    "You have an unclaimed package. Confirm your address and pay a small redelivery fee.",
    "Your crypto wallet needs verification. Enter your recovery phrase to secure it.",
    "Dear customer, reconfirm your login to continue using your profile.",
    "Hi grandma, I lost my phone, this is my new number, I need help urgently.",
    "Your tax refund is pending. Provide your bank details to receive it.",
]


def main():
    X, y = load()
    print(f">> Сообщений: {len(X)}", flush=True)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    Xtr = Xtr + AUGMENT_HAM + AUGMENT_SPAM
    ytr = ytr + ["ham"] * len(AUGMENT_HAM) + ["spam"] * len(AUGMENT_SPAM)
    print(f">> Train: {len(Xtr)} (+{len(AUGMENT_HAM)+len(AUGMENT_SPAM)} современных)  |  "
          f"Test (модель не видела): {len(Xte)}", flush=True)
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2),
                                  min_df=2, sublinear_tf=True, strip_accents="unicode")),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, C=4.0)),
    ])
    print(">> Обучаю...", flush=True)
    pipe.fit(Xtr, ytr)
    pred = pipe.predict(Xte)
    acc = accuracy_score(yte, pred) * 100
    prec = precision_score(yte, pred, pos_label="spam") * 100
    rec = recall_score(yte, pred, pos_label="spam") * 100
    f1 = f1_score(yte, pred, pos_label="spam") * 100
    joblib.dump(pipe, MODEL)
    print("=" * 56)
    print("ML-МОДЕЛЬ — честный тест на отложенной выборке")
    print("=" * 56)
    print(f"  Accuracy:  {acc:5.1f}%")
    print(f"  Precision: {prec:5.1f}%")
    print(f"  Recall:    {rec:5.1f}%")
    print(f"  F1-score:  {f1:5.1f}%")
    print("=" * 56)
    print(f"  Модель сохранена: {os.path.basename(MODEL)}")


if __name__ == "__main__":
    main()
