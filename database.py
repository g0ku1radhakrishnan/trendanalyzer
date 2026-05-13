import sqlite3
import pandas as pd
import os
from datetime import datetime


# Database file location
DB_PATH = "data/trends_history.db"

def init_database():
    """Create database and tables if they don't exist"""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Table for news articles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS news_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            fetched_at  TEXT NOT NULL,
            title       TEXT,
            publisher   TEXT,
            topic       TEXT,
            sentiment   TEXT,
            source      TEXT
        )
    """)

    # Table for YouTube videos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS youtube_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            fetched_at  TEXT NOT NULL,
            title       TEXT,
            channel     TEXT,
            views       INTEGER,
            likes       INTEGER,
            comments    INTEGER,
            trend_score REAL
        )
    """)

    # Table for trend scores over time
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trend_scores (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            fetched_at  TEXT NOT NULL,
            topic       TEXT,
            article_count INTEGER,
            trend_score REAL,
            avg_sentiment REAL,
            status      TEXT
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Database initialized!")

def save_news_to_db(news_df):
    """Save news articles to database"""
    if news_df is None or len(news_df) == 0:
        return

    conn = sqlite3.connect(DB_PATH)
    fetched_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for _, row in news_df.iterrows():
        conn.execute("""
            INSERT INTO news_history
            (fetched_at, title, publisher, topic, sentiment, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            fetched_at,
            row.get("title", ""),
            row.get("publisher", ""),
            row.get("topic", ""),
            row.get("sentiment", ""),
            row.get("source", "news")
        ))

    conn.commit()
    conn.close()
    print(f"✅ Saved {len(news_df)} news articles to database!")

def save_youtube_to_db(youtube_df):
    """Save YouTube data to database"""
    if youtube_df is None or len(youtube_df) == 0:
        return

    conn = sqlite3.connect(DB_PATH)
    fetched_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for _, row in youtube_df.iterrows():
        conn.execute("""
            INSERT INTO youtube_history
            (fetched_at, title, channel, views, likes, comments)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            fetched_at,
            row.get("title", ""),
            row.get("channel", ""),
            int(row.get("views", 0)),
            int(row.get("likes", 0)),
            int(row.get("comments", 0))
        ))

    conn.commit()
    conn.close()
    print(f"✅ Saved {len(youtube_df)} YouTube videos to database!")

def save_trend_scores_to_db(predictions_df):
    """Save trend prediction scores to database"""
    if predictions_df is None or len(predictions_df) == 0:
        return

    conn = sqlite3.connect(DB_PATH)
    fetched_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for _, row in predictions_df.iterrows():
        conn.execute("""
            INSERT INTO trend_scores
            (fetched_at, topic, article_count,
             trend_score, avg_sentiment, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            fetched_at,
            row.get("Topic", ""),
            int(row.get("Articles", 0)),
            float(row.get("Trend Score", 0)),
            float(row.get("Avg Sentiment", 0)),
            row.get("Status", "")
        ))

    conn.commit()
    conn.close()
    print("✅ Saved trend scores to database!")

def get_trend_history(topic=None, days=7):
    """Get trend score history for a topic"""
    conn = sqlite3.connect(DB_PATH)

    if topic:
        query = """
            SELECT fetched_at, topic, trend_score,
                   avg_sentiment, status
            FROM trend_scores
            WHERE topic = ?
            AND fetched_at >= datetime('now', ?)
            ORDER BY fetched_at ASC
        """
        df = pd.read_sql_query(
            query, conn,
            params=(topic, f"-{days} days")
        )
    else:
        query = """
            SELECT fetched_at, topic, trend_score,
                   avg_sentiment, status
            FROM trend_scores
            WHERE fetched_at >= datetime('now', ?)
            ORDER BY fetched_at ASC
        """
        df = pd.read_sql_query(
            query, conn,
            params=(f"-{days} days",)
        )

    conn.close()
    return df

def get_news_history(days=7):
    """Get news history from database"""
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT fetched_at, title, publisher,
               topic, sentiment
        FROM news_history
        WHERE fetched_at >= datetime('now', ?)
        ORDER BY fetched_at DESC
    """
    df = pd.read_sql_query(
        query, conn,
        params=(f"-{days} days",)
    )
    conn.close()
    return df

def get_fetch_count():
    """Get total number of fetches done"""
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(DISTINCT fetched_at) FROM trend_scores"
    )
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_all_topics():
    """Get list of all tracked topics"""
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT topic FROM trend_scores"
    )
    topics = [row[0] for row in cursor.fetchall()]
    conn.close()
    return topics