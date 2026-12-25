import os
import json
import urllib.request
import urllib.parse

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def get_candles():
    url = "https://data-api.binance.vision/api/v3/klines?symbol=PAXGUSDT&interval=15m&limit=200"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode())
    closes = [float(c[4]) for c in data]
    highs = [float(c[2]) for c in data]
    lows = [float(c[3]) for c in data]
    return closes, highs, lows

def ema(values, period):
    k = 2 / (period + 1)
    result = values[0]
    for v in values[1:]:
        result = v * k + result * (1 - k)
    return result

def rsi(values, period=14):
    gains, losses = [], []
    for i in range(1, len(values)):
        diff = values[i] - values[i-1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def atr(highs, lows, closes, period=14):
    ranges = []
    for i in range(1, len(closes)):
        ranges.append(max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i-1]),
            abs(lows[i] - closes[i-1])
        ))
    return sum(ranges[-period:]) / period

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    with urllib.request.urlopen(url, data=data, timeout=30) as r:
        return r.read().decode()

closes, highs, lows = get_candles()
price = closes[-1]
ema20 = ema(closes, 20)
ema50 = ema(closes, 50)
r = rsi(closes)
a = atr(highs, lows, closes)
support = min(lows[-48:])
resistance = max(highs[-48:])

score = 0
if ema20 > ema50: score += 1
else: score -= 1
if price > ema20: score += 1
else: score -= 1
if 50 < r < 70: score += 1
elif 30 < r < 50: score -= 1

if score >= 2:
    signal = "🟢 شراء"
    sl = price - a * 1.5
    tp = price + a * 3
elif score <= -2:
    signal = "🔴 بيع"
    sl = price + a * 1.5
    tp = price - a * 3
else:
    signal = "⚪ انتظار، ماكو إشارة واضحة"
    sl = tp = 0

msg = (
    f"🥇 إشارة الذهب (15 دقيقة)\n\n"
    f"{signal}\n"
    f"السعر: {price:,.2f} $\n"
    f"RSI: {r:.1f}\n"
    f"الدعم: {support:,.2f}\n"
    f"المقاومة: {resistance:,.2f}\n"
)
if sl:
    msg += f"\nوقف الخسارة: {sl:,.2f}\nالهدف: {tp:,.2f}"

if sl:
    print(send_message(msg))
    
