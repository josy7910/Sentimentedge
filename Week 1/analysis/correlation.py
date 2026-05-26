import pandas as pd
from scipy.stats import pearsonr
from sqlalchemy import text
from database import engine
from config import STOCKS

def get_correlation(symbol):
    prices_df = pd.read_sql(
        f"SELECT price, timestamp FROM stock_prices WHERE symbol='{symbol}'",
        engine, parse_dates=["timestamp"]
    )
    sentiment_df = pd.read_sql(
        f"SELECT score, timestamp FROM sentiment_data WHERE symbol='{symbol}'",
        engine, parse_dates=["timestamp"]
    )

    if prices_df.empty or sentiment_df.empty:
        return None

    prices_df = prices_df.set_index("timestamp").resample("15min").mean().dropna()
    sentiment_df = sentiment_df.set_index("timestamp").resample("15min").mean().dropna()

    combined = prices_df.join(sentiment_df, how="inner", lsuffix="_price", rsuffix="_sentiment")
    combined.columns = ["price", "sentiment"]

    if len(combined) < 5:
        return {"symbol": symbol, "correlation": None, "message": "Not enough data yet"}

    corr, pvalue = pearsonr(combined["sentiment"], combined["price"])
    return {
        "symbol": symbol,
        "correlation": round(corr, 4),
        "p_value": round(pvalue, 4),
        "data_points": len(combined),
        "combined": combined
    }

if __name__ == "__main__":
    for s in STOCKS:
        result = get_correlation(s)
        print(result)