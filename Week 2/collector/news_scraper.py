import requests
from datetime import datetime
from sqlalchemy import text
from database import engine
from config import NEWS_API_KEY, STOCKS

COMPANY_NAMES = {
    "TSLA": "Tesla",
    "NVDA": "Nvidia",
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "AMZN": "Amazon",
    "GOOGL": "Google"
}

def fetch_and_store_news():
    for symbol in STOCKS:
        company = COMPANY_NAMES[symbol]
        url = (
            f"https://newsapi.org/v2/everything?"
            f"q={company}&language=en&sortBy=publishedAt"
            f"&pageSize=10&apiKey={NEWS_API_KEY}"
        )
        response = requests.get(url).json()

        if response.get("status") != "ok":
            print(f"News API error for {symbol}: {response.get('message')}")
            continue

        for article in response.get("articles", []):
            headline = article.get("title", "")
            article_url = article.get("url", "")
            if not headline:
                continue

            with engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO sentiment_data (symbol, source, headline, url, score, timestamp)
                    VALUES (:symbol, :source, :headline, :url, :score, :timestamp)
                """), {
                    "symbol": symbol,
                    "source": "news",
                    "headline": headline,
                    "url": article_url,
                    "score": 0.0,
                    "timestamp": datetime.now()
                })
                conn.commit()

        print(f"Stored news headlines for {symbol}")

if __name__ == "__main__":
    fetch_and_store_news()