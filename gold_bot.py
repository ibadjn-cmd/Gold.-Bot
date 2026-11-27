import os, requests, datetime

TOKEN = os.environ["TG_TOKEN"]
CHAT_ID = os.environ["TG_CHAT_ID"]
ALERT_PERCENT = 65

url = "https://data-api.binance.vision/api/v3/klines"
k = requests.get(url, params={"symbol": "PAXGUSDT", "interval": "15m", "limit": 2}, timeout=15).json()[0]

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

requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
              data={"chat_id": CHAT_ID, "text": msg}, timeout=15)
