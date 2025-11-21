from flask import Flask, render_template, abort
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

app = Flask(__name__)

ASSETS = {
    "AMZN": {
        "name": "Amazon",
        "img": "amazon_neon.png",       
        "base": 3350.0,
        "msg": "Tu crush financiero 💛"
    },
    "AAPL": {
        "name": "Apple",
        "img": "apple_neon.png",      
        "base": 174.0,
        "msg": "Tan elegante como tú 💚"
    },
    "BTC": {
        "name": "Bitcoin",
        "img": "bitcoin_neon.png",    
        "base": 42000.0,
        "msg": "El loco del grupo 🔥"
    },
}


def gen_history(base, days=60):
    rng = np.random.default_rng()
    price = base

    dates, prices = [], []

    for i in range(days):
        price *= 1 + rng.normal(0, 0.02)
        price = max(price, 0.01)

        dates.append((datetime.now() - timedelta(days=days - i)).strftime("%Y-%m-%d"))
        prices.append(round(price, 2))

    return pd.DataFrame({"date": dates, "price": prices})


@app.route("/")
def home():
    return render_template("index.html", ASSETS=ASSETS)


@app.route("/activo/<symbol>")
def activo(symbol):
    if symbol not in ASSETS:
        abort(404)

    info = ASSETS[symbol]

    df = gen_history(info["base"])
    df["sma7"] = df["price"].rolling(7).mean().round(2)
    df["sma14"] = df["price"].rolling(14).mean().round(2)

    sma7_clean = df["sma7"].where(pd.notnull(df["sma7"]), None).tolist()
    sma14_clean = df["sma14"].where(pd.notnull(df["sma14"]), None).tolist()

    return render_template(
        "index.html",
        ASSETS=ASSETS,
        activo_seleccionado=symbol,
        info=info,
        fechas=df["date"].tolist(),
        precios=df["price"].tolist(),
        sma7_list=sma7_clean,
        sma14_list=sma14_clean
    )


if __name__ == "__main__":
    app.run(debug=True)
