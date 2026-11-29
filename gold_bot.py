import os, requests, datetime

TOKEN = os.environ["TG_TOKEN"]
CHAT_ID = os.environ["TG_CHAT_ID"]
ALERT_PERCENT = 65
URL = "https://data-api.binance.vision/api/v3/klines"
SESSIONS = {0: "ASIA", 8: "LONDON", 13: "NEW YORK"}  # UTC hours


def send(text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  data={"chat_id": CHAT_ID, "text": text}, timeout=15)


# ---- 15-minute update ----
k = requests.get(URL, params={"symbol": "PAXGUSDT", "interval": "15m", "limit": 2}, timeout=15).json()[0]

total, buy = float(k[5]), float(k[9])
sell = total - buy
buy_pct = buy / total * 100 if total else 50
time = datetime.datetime.utcfromtimestamp(k[0] / 1000).strftime("%H:%M UTC")

msg = (f"PAXG Gold 15-min ({time})\n"
       f"Price: ${float(k[4]):,.2f}\n"
       f"Trades: {k[8]}\n"
       f"Bought: {buy:.3f} PAXG ({buy_pct:.0f}%)\n"
       f"Sold: {sell:.3f} PAXG ({100 - buy_pct:.0f}%)")
if buy_pct >= ALERT_PERCENT:
    msg += "\nSTRONG BUYING"
elif 100 - buy_pct >= ALERT_PERCENT:
    msg += "\nSTRONG SELLING"
send(msg)


# ---- Session open signal (Asia, London, New York) ----
now = datetime.datetime.utcnow()
if now.hour in SESSIONS and now.minute < 15:
    session = SESSIONS[now.hour]
    kl = requests.get(URL, params={"symbol": "PAXGUSDT", "interval": "1h", "limit": 9}, timeout=15).json()[:-1]

    s_total = sum(float(x[5]) for x in kl)
    s_buy = sum(float(x[9]) for x in kl)
    s_pct = s_buy / s_total * 100 if s_total else 50
    open_p, close_p = float(kl[0][1]), float(kl[-1][4])
    change = (close_p - open_p) / open_p * 100

    high = max(float(x[2]) for x in kl)
    low = min(float(x[3]) for x in kl)
    risk = max((high - low) * 0.5, close_p * 0.001)

    if s_pct >= 55 and change > 0:
        signal = "BUY"
        sl, tp = close_p - risk, close_p + risk * 2
    elif s_pct <= 45 and change < 0:
        signal = "SELL"
        sl, tp = close_p + risk, close_p - risk * 2
    else:
        signal = "WAIT"

    text = (f"{session} SESSION OPEN\n"
            f"Price: ${close_p:,.2f}\n"
            f"Last 8h change: {change:+.2f}%\n"
            f"Buyers: {s_pct:.0f}%  Sellers: {100 - s_pct:.0f}%\n"
            f"SIGNAL: {signal}")
    if signal != "WAIT":
        text += (f"\nEntry: ${close_p:,.2f}"
                 f"\nTP: ${tp:,.2f}"
                 f"\nSL: ${sl:,.2f}")
    send(text)
