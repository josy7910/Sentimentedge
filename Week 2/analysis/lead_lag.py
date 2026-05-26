import pandas as pd
from scipy.stats import pearsonr
from database import engine
from config import STOCKS

def compute_lead_lag(symbol, max_lag=5):
    prices_df = pd.read_sql(
        f"SELECT price, timestamp FROM stock_prices WHERE symbol='{symbol}'",
        engine, parse_dates=["timestamp"]
    )
    sentiment_df = pd.read_sql(
        f"SELECT score, timestamp FROM sentiment_data WHERE symbol='{symbol}'",
        engine, parse_dates=["timestamp"]
    )

    if prices_df.empty or sentiment_df.empty:
        print(f"Not enough data for {symbol}")
        return

    prices_df = prices_df.set_index("timestamp").resample("15min").mean().dropna()
    sentiment_df = sentiment_df.set_index("timestamp").resample("15min").mean().dropna()
    combined = prices_df.join(sentiment_df, how="inner", lsuffix="_price", rsuffix="_sentiment")
    combined.columns = ["price", "sentiment"]

    if len(combined) < 5:
        print(f"Not enough data points for {symbol} yet")
        return

    print(f"\n--- Lead-Lag Analysis for {symbol} ---")
    best_corr = 0
    best_lag = 0

    for lag in range(-max_lag, max_lag + 1):
        shifted = combined["sentiment"].shift(lag)
        valid = combined["price"].align(shifted, join="inner")
        if len(valid[0].dropna()) < 3:
            continue
        try:
            corr, pval = pearsonr(
                combined["price"].iloc[max_lag:-max_lag],
                combined["sentiment"].shift(lag).iloc[max_lag:-max_lag]
            )
            print(f"Lag {lag:+d} → Correlation: {corr:.4f}, P-value: {pval:.4f}")
            if abs(corr) > abs(best_corr):
                best_corr = corr
                best_lag = lag
        except:
            continue

    print(f"\nBest lag for {symbol}: {best_lag} intervals")
    if best_lag > 0:
        print(f"→ Sentiment LEADS price by {best_lag * 15} minutes")
    elif best_lag < 0:
        print(f"→ Price LEADS sentiment by {abs(best_lag) * 15} minutes")
    else:
        print(f"→ Sentiment and price move together")

if __name__ == "__main__":
    for s in STOCKS:
        compute_lead_lag(s)