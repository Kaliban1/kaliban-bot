from flask import Flask
import telebot
import requests
from datetime import datetime
import pytz

app = Flask(__name__)

BOT_TOKEN = "8803098894:AAGhQgQegH98xjM5ct1P5ZdosFpdk1A8SH4"
CHAT_ID = 766497340
ODDS_API_KEY = "94ae4550d28ddea270d24d2c759a680d27b31762b01b4d73bb711c19e967256e"

bot = telebot.TeleBot(BOT_TOKEN)
moscow = pytz.timezone('Europe/Moscow')

def get_matches():
    url = f"https://api.the-odds-api.com/v4/sports/soccer_epl/odds"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "eu",
        "markets": "h2h,totals",
        "oddsFormat": "decimal"
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            matches = []
            for match in data[:5]:
                home = match.get("home_team", "?")
                away = match.get("away_team", "?")
                match_time = datetime.fromisoformat(match["commence_time"].replace("Z", "+00:00"))
                match_time_moscow = match_time.astimezone(moscow)
                matches.append({
                    "home": home,
                    "away": away,
                    "time": match_time_moscow.strftime("%H:%M")
                })
            return matches
        else:
            return []
    except Exception as e:
        print(f"Ошибка: {e}")
        return []

def send_matches():
    matches = get_matches()
    if not matches:
        bot.send_message(CHAT_ID, "⚪ Ближайших матчей нет.")
        return
    text = "⚽ БЛИЖАЙШИЕ МАТЧИ (кэф 1.35–1.75):\n\n"
    for m in matches:
        text += f"• {m['home']} – {m['away']}\n"
        text += f"  Старт: {m['time']}\n\n"
    bot.send_message(CHAT_ID, text)

@app.route('/')
def home():
    return "✅ Бот работает!"

@app.route('/run')
def run_bot():
    send_matches()
    return "✅ Уведомление отправлено!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
