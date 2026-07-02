from flask import Flask, render_template, request
import yfinance as yf
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

app = Flask(__name__)

# ---------------- AI CORE FUNCTION ----------------
def predict_stock(closes):
    X = np.arange(len(closes)).reshape(-1, 1)
    y = closes

    model = LinearRegression()
    model.fit(X, y)

    next_day = np.array([[len(closes)]])
    prediction = model.predict(next_day)[0]

    return prediction

# ---------------- CONFIDENCE SCORE ----------------
def confidence(closes):
    changes = np.diff(closes)
    volatility = np.std(changes)

    # Simple confidence model (lower volatility = higher confidence)
    conf = max(0, 100 - (volatility / np.mean(closes)) * 100)
    return round(conf, 2)

# ---------------- FLASK APP ----------------
@app.route("/", methods=["GET", "POST"])
def home():
    ticker = "AAPL"

    if request.method == "POST":
        ticker = request.form.get("ticker", "AAPL").upper()

    stock = yf.Ticker(ticker)
    hist = stock.history(period="1y")

    if hist.empty:
        return render_template("index.html", error="No data found")

    closes = hist["Close"].values

    # ---------------- MAIN AI PREDICTION ----------------
    prediction = predict_stock(closes)
    current_price = float(closes[-1])

    # ---------------- MOVING AVERAGES ----------------
    ma7 = np.mean(closes[-7:]) if len(closes) >= 7 else np.mean(closes)
    ma21 = np.mean(closes[-21:]) if len(closes) >= 21 else np.mean(closes)

    # ---------------- TREND ANALYSIS ----------------
    trend = "UP 📈" if prediction > current_price else "DOWN 📉"

    # ---------------- TRADE SIGNAL ----------------
    if ma7 > ma21 and current_price > ma7:
        signal = "BUY 🟢"
    elif ma7 < ma21 and current_price < ma7:
        signal = "SELL 🔴"
    else:
        signal = "HOLD ⏳"

    # ---------------- RISK LEVEL ----------------
    volatility = np.std(closes[-15:])
    risk = "HIGH ⚠️" if volatility > current_price * 0.04 else "LOW 🟢"

    # ---------------- AI CONFIDENCE ----------------
    conf = confidence(closes)

    # ---------------- CHART DATA ----------------
    data = []
    for i, price in enumerate(closes):
        data.append({"day": i, "price": float(price)})

    return render_template(
        "index.html",
        ticker=ticker,
        data=data,
        prediction=round(prediction, 2),
        current_price=round(current_price, 2),
        ma7=round(ma7, 2),
        ma21=round(ma21, 2),
        trend=trend,
        signal=signal,
        risk=risk,
        confidence=conf
    )

if __name__ == "__main__":
    app.run(debug=True)