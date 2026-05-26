import yfinance as yf
from sqlalchemy import text
from database import engine
from config import STOCKS
from datetime import datetime

def fetch_and_store_prices():
    for symbol in STOCKS:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d", interval="1m")
        
        if data.empty:
            print(f"No data for {symbol}")
            continue
        
        latest = data.iloc[-1]
        price = round(latest["Close"], 2)
        timestamp = datetime.now()

        with engine.connect() as conn:
            conn.execute(text("""
                INSERT INTO stock_prices (symbol, price, timestamp)
                VALUES (:symbol, :price, :timestamp)
            """), {"symbol": symbol, "price": price, "timestamp": timestamp})
            conn.commit()

        print(f"{symbol}: ${price} at {timestamp}")

if __name__ == "__main__":
    fetch_and_store_prices()