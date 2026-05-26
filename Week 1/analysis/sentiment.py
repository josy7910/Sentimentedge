import os
os.environ["TRANSFORMERS_OFFLINE"] = "1"
from transformers import pipeline
from sqlalchemy import text
from database import engine

# Load FinBERT — downloads once, cached after
print("Loading FinBERT model...")
sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model="ProsusAI/finbert"
)

LABEL_MAP = {
    "positive": 1.0,
    "neutral": 0.0,
    "negative": -1.0
}

def score_unscored_headlines():
    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT id, headline FROM sentiment_data WHERE score = 0.0
        """)).fetchall()

    print(f"Scoring {len(rows)} headlines...")

    for row in rows:
        try:
            result = sentiment_pipeline(row.headline[:512])[0]
            score = LABEL_MAP.get(result["label"].lower(), 0.0)
        except Exception as e:
            print(f"Error scoring: {e}")
            score = 0.0

        with engine.connect() as conn:
            conn.execute(text("""
                UPDATE sentiment_data SET score = :score WHERE id = :id
            """), {"score": score, "id": row.id})
            conn.commit()

    print("Sentiment scoring done.")

if __name__ == "__main__":
    score_unscored_headlines()


    
    