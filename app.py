import streamlit as st
import pandas as pd
import plotly.express as px
import os

from news_collector    import fetch_news_data
from trend_analyzer    import analyze_trends
from youtube_collector import fetch_youtube_trending
from trend_predictor import (
    predict_news_trends,
    predict_youtube_trends,
    get_rising_keywords
)
from database import (
    init_database,
    save_news_to_db,
    save_youtube_to_db,
    save_trend_scores_to_db,
    get_trend_history,
    get_fetch_count,
    get_all_topics
)
from email_alerts import (
    save_alert_config,
    load_alert_config,
    check_and_send_alerts
)
def load_css():
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.set_page_config(
    page_title="Trend Analyzer",
    page_icon="📊",
    layout="wide"
)

load_css()
# Initialize database
init_database()

st.markdown("""
    <div style='text-align: center; padding: 20px 0 10px 0;'>
        <h1 style='font-size: 3rem; margin-bottom: 0;'>
            📊 Social Media Trend Analyzer
        </h1>
        <p style='color: #a0a0c0; font-size: 1.1rem; margin-top: 8px;'>
            🔴 Live trends from News + YouTube • Updated in real time
        </p>
    </div>
""", unsafe_allow_html=True)
# ── Sidebar ──────────────────────────────────────────────
st.sidebar.header("🔑 API Keys")
news_key    = st.sidebar.text_input("News API Key",    type="password")
youtube_key = st.sidebar.text_input("YouTube API Key", type="password")

# ── Alert Settings ────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.subheader("🔔 Email Alerts")

alert_config = load_alert_config()

with st.sidebar.expander("⚙️ Configure Alerts"):
    sender_email = st.text_input(
        "Your Gmail",
        value=alert_config.get(
            "sender_email", ""
        ) if alert_config else ""
    )
    app_password = st.text_input(
        "Gmail App Password",
        type="password",
        value=alert_config.get(
            "app_password", ""
        ) if alert_config else ""
    )
    receiver_email = st.text_input(
        "Send alerts to (email)",
        value=alert_config.get(
            "receiver_email", ""
        ) if alert_config else ""
    )
    keywords_input = st.text_input(
        "Watch keywords (comma separated)",
        value=",".join(
            alert_config.get("keywords", [])
        ) if alert_config else "AI,cricket,india"
    )
    threshold = st.slider(
        "Alert threshold (trend score)",
        min_value=5,
        max_value=50,
        value=alert_config.get(
            "threshold", 15
        ) if alert_config else 15
    )

    if st.button("💾 Save Alert Settings"):
        keywords = [
            k.strip()
            for k in keywords_input.split(",")
            if k.strip()
        ]
        save_alert_config(
            sender_email,
            app_password,
            receiver_email,
            keywords,
            threshold
        )
        st.success("Alert settings saved! ✅")

# Show alert status
if alert_config:
    st.sidebar.markdown("🟢 Alerts configured")
else:
    st.sidebar.markdown("🔴 Alerts not configured")

st.sidebar.markdown("---")
fetch_btn = st.sidebar.button("🔄 Fetch Latest Data", type="primary")

# ── Fetch Data ───────────────────────────────────────────
news_df    = None
youtube_df = None

if fetch_btn:
    if not news_key:
        st.sidebar.error("Please enter News API key!")
    else:
        with st.spinner("Fetching News data..."):
            news_df = fetch_news_data(news_key)
        if youtube_key:
            with st.spinner("Fetching YouTube trending..."):
                youtube_df = fetch_youtube_trending(youtube_key)

        if news_df is not None and len(news_df) > 0:
            predictions_df = predict_news_trends(news_df)

    # Save to database
    with st.spinner("Saving to database..."):
        save_news_to_db(news_df)
        save_youtube_to_db(youtube_df)
        save_trend_scores_to_db(predictions_df)

    # Check and send alerts
    with st.spinner("Checking alerts..."):
        alert_sent = check_and_send_alerts(
            predictions_df
        )
        if alert_sent:
            st.sidebar.success(
                "🚨 Alert email sent! ✅"
            )
        else:
            st.sidebar.success("Fetched & Saved! ✅")

# ── Load Saved Data ──────────────────────────────────────
else:
    if os.path.exists("data/news_articles.csv"):
        news_df = pd.read_csv("data/news_articles.csv")
        st.sidebar.info(f"Loaded {len(news_df)} saved articles")
    if os.path.exists("data/youtube_trending.csv"):
        youtube_df = pd.read_csv("data/youtube_trending.csv")

# ── Stop if No Data ──────────────────────────────────────
if news_df is None or len(news_df) == 0:
    st.info("👈 Enter your API keys in the sidebar and click Fetch!")
    st.stop()

# ── Analyze ──────────────────────────────────────────────
results          = analyze_trends(news_df=news_df)
sentiment_counts = results["sentiment_counts"]

# ── Metrics ──────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
        <div style='background: linear-gradient(135deg, #1e1e3f, #2d2d5e);
                    border: 1px solid #00d2ff33; border-radius: 16px;
                    padding: 20px; text-align: center;
                    box-shadow: 0 4px 20px rgba(0,210,255,0.1);'>
            <div style='font-size: 2rem; color: #00d2ff; font-weight: 800;'>
                {len(news_df)}
            </div>
            <div style='color: #a0a0c0; font-size: 0.9rem;'>
                Total Analyzed
            </div>
        </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
        <div style='background: linear-gradient(135deg, #1a3a2a, #2d5e3d);
                    border: 1px solid #2ecc7133; border-radius: 16px;
                    padding: 20px; text-align: center;
                    box-shadow: 0 4px 20px rgba(46,204,113,0.1);'>
            <div style='font-size: 2rem; color: #2ecc71; font-weight: 800;'>
                {sentiment_counts.get("Positive", 0)}
            </div>
            <div style='color: #a0a0c0; font-size: 0.9rem;'>
                Positive 😊
            </div>
        </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
        <div style='background: linear-gradient(135deg, #2a2a3a, #3d3d5e);
                    border: 1px solid #95a5a633; border-radius: 16px;
                    padding: 20px; text-align: center;
                    box-shadow: 0 4px 20px rgba(149,165,166,0.1);'>
            <div style='font-size: 2rem; color: #95a5a6; font-weight: 800;'>
                {sentiment_counts.get("Neutral", 0)}
            </div>
            <div style='color: #a0a0c0; font-size: 0.9rem;'>
                Neutral 😐
            </div>
        </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
        <div style='background: linear-gradient(135deg, #3a1a1a, #5e2d2d);
                    border: 1px solid #e74c3c33; border-radius: 16px;
                    padding: 20px; text-align: center;
                    box-shadow: 0 4px 20px rgba(231,76,60,0.1);'>
            <div style='font-size: 2rem; color: #e74c3c; font-weight: 800;'>
                {sentiment_counts.get("Negative", 0)}
            </div>
            <div style='color: #a0a0c0; font-size: 0.9rem;'>
                Negative 😔
            </div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("---")

# ── Trending Topics Chart ─────────────────────────────────
st.subheader("🔥 Top Trending Topics")
keywords = results["top_keywords"]
if keywords:
    kdf = pd.DataFrame(keywords, columns=["Keyword","Mentions"])
    fig = px.bar(
        kdf, x="Mentions", y="Keyword",
        orientation="h",
        color="Mentions",
        color_continuous_scale="Tealgrn",
        title="Most mentioned keywords",
        template="plotly_dark"    # ← add this line to every chart

    )
fig.update_layout(
    yaxis=dict(autorange="reversed"),
    height=500,
    paper_bgcolor="rgba(0,0,0,0)",   # transparent background
    plot_bgcolor="rgba(0,0,0,0)",    # transparent background
    font=dict(color="#a0a0c0")
)

st.markdown("---")

# ── Sentiment + News Table ────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("😊 Sentiment Breakdown")
    sdf  = pd.DataFrame(
        list(sentiment_counts.items()),
        columns=["Sentiment","Count"]
    )
    fig2 = px.pie(
        sdf, values="Count", names="Sentiment",
        color="Sentiment",
        color_discrete_map={
            "Positive":"#2ecc71",
            "Neutral" :"#95a5a6",
            "Negative":"#e74c3c"
        }
    )
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.subheader("📰 Latest News")
    if "sentiment" in news_df.columns:
        top = news_df[["title","publisher","topic","sentiment"]].head(8)
        top.columns = ["Title","Publisher","Topic","Sentiment"]
        st.dataframe(top, use_container_width=True)

# ── News by Topic ─────────────────────────────────────────
st.markdown("---")
st.subheader("📰 News by Topic")
topic    = st.selectbox("Choose topic", news_df["topic"].unique())
filtered = news_df[news_df["topic"]==topic][
    ["title","publisher","sentiment"]].head(10)
filtered.columns = ["Title","Publisher","Sentiment"]
st.dataframe(filtered, use_container_width=True)
# ── Trend Predictions ─────────────────────────────────────
st.markdown("---")
st.subheader("🔮 Trend Predictions")
st.caption("AI predicts which topics are rising or falling")

col_pred1, col_pred2 = st.columns(2)

with col_pred1:
    st.markdown("#### 📰 News Topic Predictions")
    predictions_df = predict_news_trends(news_df)
    st.dataframe(predictions_df, use_container_width=True)

with col_pred2:
    st.markdown("#### 📊 Trend Score Chart")
    fig_pred = px.bar(
        predictions_df,
        x="Trend Score",
        y="Topic",
        orientation="h",
        color="Trend Score",
        color_continuous_scale="RdYlGn",
        title="Which topics are hottest right now?"
    )
    fig_pred.update_layout(
        yaxis=dict(autorange="reversed"),
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#a0a0c0")
    )
    st.plotly_chart(fig_pred, use_container_width=True)

# Rising keywords
st.markdown("---")
st.subheader("⚡ Rising Keywords Right Now")
st.caption("Keywords gaining momentum across all news")

rising_df = get_rising_keywords(news_df)
if not rising_df.empty:
    col_k1, col_k2 = st.columns(2)

    with col_k1:
        st.dataframe(rising_df, use_container_width=True)

    with col_k2:
        fig_k = px.bar(
            rising_df,
            x="Keyword",
            y="Mentions",
            color="Mentions",
            color_continuous_scale="Reds",
            title="Keyword Momentum"
        )
        st.plotly_chart(fig_k, use_container_width=True)

# YouTube trend predictions
if youtube_df is not None and len(youtube_df) > 0:
    st.markdown("---")
    st.subheader("▶️ YouTube Trend Predictions")
    st.caption("Which videos are going viral vs fading?")

    yt_pred = predict_youtube_trends(youtube_df)
    if not yt_pred.empty:
        st.dataframe(yt_pred, use_container_width=True)

        # Viral vs Trending vs Stable pie
        status_counts = yt_pred["Status"].value_counts()
        fig_vt = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Video Status Distribution",
            color_discrete_sequence=[
                "#e74c3c","#f39c12","#95a5a6","#3498db"
            ]
        )
        st.plotly_chart(fig_vt, use_container_width=True)
# ── YouTube Trending Section ──────────────────────────────
st.markdown("---")
st.subheader("▶️ YouTube Trending in India")

if youtube_df is not None and len(youtube_df) > 0:

    y1, y2, y3 = st.columns(3)
    y1.metric("Trending Videos", len(youtube_df))
    y2.metric("Total Views",     f"{youtube_df['views'].sum():,}")
    y3.metric("Total Likes",     f"{youtube_df['likes'].sum():,}")

    st.subheader("🔥 Top 10 Trending Videos")
    top_videos = youtube_df.nlargest(10, "views")[
        ["title","channel","views","likes","comments"]
    ].copy()
    top_videos["views"]    = top_videos["views"].apply(lambda x: f"{x:,}")
    top_videos["likes"]    = top_videos["likes"].apply(lambda x: f"{x:,}")
    top_videos["comments"] = top_videos["comments"].apply(lambda x: f"{x:,}")
    top_videos.columns     = ["Title","Channel","Views","Likes","Comments"]
    st.dataframe(top_videos, use_container_width=True)

    st.subheader("📊 Views Comparison")
    top10  = youtube_df.nlargest(10, "views")
    fig_yt = px.bar(
        top10, x="views", y="title",
        orientation="h",
        color="views",
        color_continuous_scale="Reds",
        title="Top 10 Most Viewed Trending Videos"
    )
    fig_yt.update_layout(yaxis=dict(autorange="reversed"), height=500)
    st.plotly_chart(fig_yt, use_container_width=True)

    st.subheader("📺 Top Channels in Trending")
    channel_counts = youtube_df["channel"].value_counts().head(10)
    fig_ch = px.pie(
        values=channel_counts.values,
        names=channel_counts.index,
        title="Which channels dominate trending?"
    )
    st.plotly_chart(fig_ch, use_container_width=True)

else:
    st.info("👈 Enter your YouTube API key in sidebar and click Fetch!")

# ── History Section ───────────────────────────────────────
st.markdown("---")
st.subheader("📅 Trend History")
st.caption("How trends changed over time")

fetch_count = get_fetch_count()
all_topics  = get_all_topics()

st.markdown(f"📊 Total fetches saved in database: **{fetch_count}**")

if all_topics:
    col_h1, col_h2 = st.columns(2)

    with col_h1:
        selected_topic = st.selectbox(
            "Select topic to see history",
            all_topics,
            key="history_topic"
        )
        days = st.slider(
            "Days of history", 1, 30, 7
        )

    history_df = get_trend_history(selected_topic, days)

    if len(history_df) > 0:
        with col_h2:
            st.markdown(f"#### {selected_topic} trend score over time")
            fig_hist = px.line(
                history_df,
                x="fetched_at",
                y="trend_score",
                title=f"{selected_topic} — Trend Score History",
                template="plotly_dark",
                markers=True
            )
            fig_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#a0a0c0"),
                xaxis_title="Time",
                yaxis_title="Trend Score"
            )
            st.plotly_chart(fig_hist, use_container_width=True)
    else:
        st.info(
            "No history yet! "
            "Fetch data a few times to see trends over time 😊"
        )
else:
    st.info("No history yet! Click Fetch to start building history!")