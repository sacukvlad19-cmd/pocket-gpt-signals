
import os
import requests
from flask import Flask, jsonify, request, send_from_directory
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
API_KEY = os.getenv("TWELVE_DATA_API_KEY")

@app.route("/")
def home():
    return send_from_directory("miniapp", "index.html")

@app.route("/api/analyze")
def analyze():
    symbol = request.args.get("symbol", "EUR/USD")
    interval = request.args.get("interval", "1min")

    allowed = ["EUR/USD", "GBP/USD", "USD/JPY",
               "AUD/USD", "USD/CAD", "USD/CHF"]
    if symbol not in allowed:
        return jsonify({"error": "Невідома валютна пара"}), 400

    if interval not in ["1min", "5min", "15min", "30min", "1h"]:
        return jsonify({"error": "Невідомий таймфрейм"}), 400

    if not API_KEY:
        return jsonify({"error": "API key не налаштований"}), 500

    try:
        response = requests.get(
            "https://api.twelvedata.com/time_series",
            params={
                "symbol": symbol,
                "interval": interval,
                "outputsize": 100,
                "apikey": API_KEY
            },
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

        if "values" not in data:
            return jsonify({
                "error": data.get("message", "Немає ринкових даних")
            }), 502

        candles = data["values"]
        closes = [float(c["close"]) for c in reversed(candles)]

        if len(closes) < 35:
            return jsonify({"error": "Недостатньо свічок"}), 502

        changes = [closes[i] - closes[i-1]
                   for i in range(1, len(closes))]
        gains = [max(x, 0) for x in changes]
        losses = [max(-x, 0) for x in changes]

        avg_gain = sum(gains[-14:]) / 14
        avg_loss = sum(losses[-14:]) / 14

        if avg_loss == 0:
            rsi = 100 if avg_gain > 0 else 50
        else:
            rsi = 100 - 100 / (1 + avg_gain / avg_loss)

        ema12 = closes[0]
        ema26 = closes[0]

        for price in closes[1:]:
            ema12 = price * (2 / 13) + ema12 * (11 / 13)
            ema26 = price * (2 / 27) + ema26 * (25 / 27)

        macd = ema12 - ema26

        if rsi < 35 and macd > 0:
            signal = "BUY"
        elif rsi > 65 and macd < 0:
            signal = "SELL"
        else:
            signal = "WAIT"

        return jsonify({
            "symbol": symbol,
            "interval": interval,
            "price": closes[-1],
            "rsi": round(rsi, 2),
            "macd": round(macd, 6),
            "signal": signal,
            "candles_count": len(closes),
            "note": "Аналітичний сигнал, не гарантія результату."
        })

    except requests.RequestException:
        return jsonify({"error": "Помилка отримання котирувань"}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
