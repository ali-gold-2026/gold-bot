import os
import json
import urllib.request
import urllib.parse

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def get_gold_price():
    url = "https://api.gold-api.com/price/XAU"
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.loads(r.read().decode())
    return float(data["price"])

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    with urllib.request.urlopen(url, data=data, timeout=30) as r:
        return r.read().decode()

price = get_gold_price()
gram_24 = price / 31.1035
gram_21 = gram_24 * 21 / 24
gram_18 = gram_24 * 18 / 24

msg = (
    "🥇 سعر الذهب هسه\n\n"
    f"الأونصة: {price:,.2f} $\n"
    f"غرام 24: {gram_24:,.2f} $\n"
    f"غرام 21: {gram_21:,.2f} $\n"
    f"غرام 18: {gram_18:,.2f} $"
)

print(send_message(msg))
