# SentimentEdge

A stock sentiment analysis dashboard that collects financial news and market data, scores headline sentiment with **FinBERT**, and shows how sentiment relates to stock price movement in an interactive **Streamlit** app.

## Features

- **Data collection:** pulls news via NewsAPI and Reddit, and stock prices via yfinance
- **Sentiment analysis:** scores each headline with FinBERT, a finance-tuned language model
- **Correlation analysis:** compares sentiment against price movement per stock
- **Interactive dashboard:** per-stock view with key metrics (including data points and correlation) and a table of the latest headlines with sentiment scores and source links
- **Scheduled pipeline:** collects and stores data automatically in a local SQLite database

## Tech Stack

Python, Streamlit, FinBERT, yfinance, NewsAPI, Reddit scraping, SQLite, pandas

## Project Structure

```
sentimentedge/
├── Week 1/
│   ├── analysis/        # sentiment scoring (FinBERT) and correlation analysis
│   ├── collector/       # news, Reddit, and stock price collectors
│   ├── dashboard/
│   │   └── app.py       # Streamlit dashboard
│   ├── data/            # SQLite database (sentimentedge.db)
│   ├── config.example.py
│   ├── database.py
│   └── scheduler.py     # runs the data pipeline
└── README.md
```

## Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/josy7910/SentimentEdge.git
   cd SentimentEdge
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```

3. **Install dependencies**
   ```bash
   pip install streamlit pandas sqlalchemy yfinance transformers torch requests
   ```

4. **Add your API keys**
   ```bash
   cd "Week 1"
   copy config.example.py config.py     # Windows
   cp config.example.py config.py       # macOS / Linux
   ```
   Open `config.py` and fill in your NewsAPI key (and Reddit credentials, if used).

## Usage

From inside the `Week 1` folder:

1. **Collect data** (run a few times so the dashboard has enough data points)
   ```bash
   python scheduler.py
   ```

2. **Launch the dashboard**
   ```bash
   streamlit run dashboard/app.py
   ```

The app opens at `http://localhost:8501`.

## Screenshots

<!-- Add a screenshot of the dashboard here -->
<!-- ![Dashboard](screenshots/dashboard.png) -->

## Author

**Josy Mol J** | [GitHub](https://github.com/josy7910)
