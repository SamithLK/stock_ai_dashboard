from flask import Flask, render_template, request
import yfinance as yf

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    ticker = "AAPL"

    if request.method == "POST":
        ticker = request.form["ticker"].upper()

    stock = yf.Ticker(ticker)
    hist = stock.history(period="3mo")

    closes = []

    data = []

    for index, row in hist.iterrows():
        closes.append(float(row["Close"]))
        data.append({
            "date": index.strftime("%Y-%m-%d"),
            "close": float(row["Close"])
        })

    # -------- AI FEATURES --------

    def moving_average(values, window):
        if len(values) < window:
            return None
        return sum(values[-window:]) / window

    ma_7 = moving_average(closes, 7)
    ma_30 = moving_average(closes, 30)

    # Trend detection
    if len(closes) >= 2:
        trend = "UP 📈" if closes[-1] > closes[-2] else "DOWN 📉"
    else:
        trend = "N/A"

    # Price change %
    if len(closes) >= 2:
        change = ((closes[-1] - closes[-2]) / closes[-2]) * 100
    else:
        change = 0

    # Buy/Sell signal (simple logic)
    if ma_7 and ma_30:
        if ma_7 > ma_30:
            signal = "BUY 🟢"
        else:
            signal = "SELL 🔴"
    else:
        signal = "HOLD ⏳"

    return render_template(
        "index.html",
        ticker=ticker,
        data=data,
        ma_7=ma_7,
        ma_30=ma_30,
        trend=trend,
        change=round(change, 2),
        signal=signal
    )

if __name__ == "__main__":
    app.run(debug=True)