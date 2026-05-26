from apscheduler.schedulers.blocking import BlockingScheduler
from collector.stock_price import fetch_and_store_prices
from collector.news_scraper import fetch_and_store_news
from collector.google_news import fetch_google_news
from analysis.sentiment import score_unscored_headlines
from config import FETCH_INTERVAL

scheduler = BlockingScheduler()

@scheduler.scheduled_job("interval", minutes=FETCH_INTERVAL)
def run_pipeline():
    print("\n--- Running Pipeline ---")
    fetch_and_store_prices()
    fetch_and_store_news()
    fetch_google_news()
    score_unscored_headlines()
    print("--- Pipeline Complete ---\n")

if __name__ == "__main__":
    print("Scheduler started. Collecting every 15 minutes.")
    run_pipeline()
    scheduler.start()