import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from sqlalchemy import text
from database import engine
from config import STOCKS

COMPANY_NAMES = {
    "TSLA": "Tesla",
    "NVDA": "Nvidia",
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "AMZN": "Amazon",
    "GOOGL": "Google"
}

def fetch_google_news():
    for symbol in STOCKS:
        company = COMPANY_NAMES.get(symbol, symbol)
        url = f"https://news.google.com/rss/search?q={company}+stock&hl=en-US&gl=US&ceid=US:en"

        response = requests.get(url)
        if response.status_code != 200:
            print(f"Google News fetch failed for {symbol}")
            continue

        root = ET.fromstring(response.content)
        items = root.findall("./channel/item")

        count = 0
        for item in items[:10]:
            headline = item.findtext("title")
            article_url = item.findtext("link")
            if not headline:
                continue

            with engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO sentiment_data (symbol, source, headline, url, score, timestamp)
                    VALUES (:symbol, :source, :headline, :url, :score, :timestamp)
                """), {
                    "symbol": symbol,
                    "source": "google_news",
                    "headline": headline,
                    "url": article_url,
                    "score": 0.0,
                    "timestamp": datetime.now()
                })
                conn.commit()
            count += 1

        print(f"Stored {count} Google News headlines for {symbol}")

if __name__ == "__main__":
    fetch_google_news()