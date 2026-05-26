import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from database import engine
from analysis.correlation import get_correlation
from config import STOCKS

st.set_page_config(page_title="SentimentEdge", layout="centered")

# Header
st.markdown("""
    <div style='background: linear-gradient(90deg, #1a1a2e, #16213e, #0f3460);
                padding: 25px; border-radius: 12px; text-align: center; margin-bottom: 20px;'>
        <h1 style='color: #e94560; margin:0;'>📈 SentimentEdge</h1>
        <p style='color: #a8b2d8; margin:0;'>Real-Time Stock Sentiment vs Price Dashboard</p>
    </div>
""", unsafe_allow_html=True)

selected = st.selectbox("🔍 Select Stock", STOCKS)

# --- Metrics Row ---
price_df = pd.read_sql(
    f"SELECT price, timestamp FROM stock_prices WHERE symbol='{selected}' ORDER BY timestamp DESC LIMIT 100",
    engine, parse_dates=["timestamp"]
)
sent_df = pd.read_sql(
    f"SELECT score, timestamp FROM sentiment_data WHERE symbol='{selected}' ORDER BY timestamp DESC LIMIT 100",
    engine, parse_dates=["timestamp"]
)

if not price_df.empty:
    latest_price = price_df.iloc[0]["price"]
    avg_sentiment = round(sent_df["score"].mean(), 2) if not sent_df.empty else 0
    sentiment_label = "😊 Positive" if avg_sentiment > 0 else ("😟 Negative" if avg_sentiment < 0 else "😐 Neutral")

    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Latest Price", f"${latest_price}")
    col2.metric("🧠 Avg Sentiment", avg_sentiment)
    col3.metric("📰 Market Mood", sentiment_label)

st.markdown("---")

# --- Price Chart ---
st.subheader(f"💹 {selected} — Live Price")
if not price_df.empty:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=price_df["timestamp"], y=price_df["price"],
        mode="lines+markers",
        line=dict(color="#00d4ff", width=2),
        marker=dict(size=6, color="#00d4ff"),
        fill="tozeroy",
        fillcolor="rgba(0, 212, 255, 0.1)",
        name="Price"
    ))
    fig.update_layout(
        paper_bgcolor="#0f3460",
        plot_bgcolor="#0f3460",
        font=dict(color="white"),
        xaxis=dict(gridcolor="#1a1a2e"),
        yaxis=dict(gridcolor="#1a1a2e"),
        height=300
    )
    st.plotly_chart(fig, use_container_width=True)

# --- Sentiment Chart ---
st.subheader(f"🧠 {selected} — Sentiment Score Over Time")
if not sent_df.empty:
    colors = sent_df["score"].map({1.0: "#00ff88", 0.0: "#a8b2d8", -1.0: "#e94560"})
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=sent_df["timestamp"], y=sent_df["score"],
        mode="lines+markers",
        line=dict(color="#f5a623", width=2),
        marker=dict(size=8, color=colors),
        name="Sentiment"
    ))
    fig2.add_hline(y=0, line_dash="dash", line_color="gray")
    fig2.update_layout(
        paper_bgcolor="#0f3460",
        plot_bgcolor="#0f3460",
        font=dict(color="white"),
        xaxis=dict(gridcolor="#1a1a2e"),
        yaxis=dict(gridcolor="#1a1a2e"),
        height=300
    )
    st.plotly_chart(fig2, use_container_width=True)

# --- Correlation ---
st.subheader("🔗 Correlation Analysis")
result = get_correlation(selected)
if result and result.get("correlation") is not None:
    col1, col2, col3 = st.columns(3)
    col1.metric("Pearson Correlation", result["correlation"])
    col2.metric("P-Value", result["p_value"])
    col3.metric("Data Points", result["data_points"])
else:
    st.info("⏳ Collecting data... check back after a few more pipeline runs.")

st.markdown("---")

# --- Headlines Table ---
st.subheader("📰 Latest Headlines & Sentiment")
headlines_df = pd.read_sql(
    f"SELECT headline, url, score, timestamp FROM sentiment_data WHERE symbol='{selected}' ORDER BY timestamp DESC LIMIT 15",
    engine, parse_dates=["timestamp"]
)
if not headlines_df.empty:
    def make_clickable(url):
        if url:
            return f'<a href="{url}" target="_blank" style="color:#00d4ff;">🔗 Source</a>'
        return "N/A"

    headlines_df["source"] = headlines_df["url"].apply(make_clickable)
    headlines_df = headlines_df.drop(columns=["url"])

    def color_score(val):
        if val == 1.0:
            return "background-color: #1a3a2a; color: #00ff88"
        elif val == -1.0:
            return "background-color: #3a1a1a; color: #e94560"
        return "background-color: #1a1a2e; color: #a8b2d8"

    styled = headlines_df.style.map(color_score, subset=["score"])
    st.write(styled.to_html(escape=False), unsafe_allow_html=True)