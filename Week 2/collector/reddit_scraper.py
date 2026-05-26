import praw
from datetime import datetime
from sqlalchemy import text
from database import engine
from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT, STOCKS

reddit = praw.Reddit(
    client_id=REDDIT_CLIENT_ID,
    client_secret=REDDIT_CLIENT_SECRET,
    user_agent=REDDIT_USER_AGENT
)

SUBREDDITS = ["stocks", "investing", "wallstreetbets"]

def fetch_and_store_reddit():
    for symbol in STOCKS:
        for subreddit_name in SUBREDDITS:
            subreddit = reddit.subreddit(subreddit_name)
            posts = subreddit.search(symbol, limit=10, sort="new")

            for post in posts:
                headline = post.title
                with engine.connect() as conn:
                    conn.execute(text("""
                        INSERT INTO sentiment_data (symbol, source, headline, score, timestamp)
                        VALUES (:symbol, :source, :headline, :score, :timestamp)
                    """), {
                        "symbol": symbol,
                        "source": "reddit",
                        "headline": headline,
                        "score": 0.0,
                        "timestamp": datetime.now()
                    })
                    conn.commit()

        print(f"Stored Reddit posts for {symbol}")

if __name__ == "__main__":
    fetch_and_store_reddit()