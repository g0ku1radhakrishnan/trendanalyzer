import pandas as pd
import numpy as np
from collections import Counter
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
import nltk
from nltk.corpus import stopwords

nltk.download("stopwords", quiet=True)
STOPWORDS = set(stopwords.words("english"))
STOPWORDS.update([
    "says","said","new","one","two","like","just","also",
    "will","get","make","want","year","time","day","news",
    "could","would","show","first","last","back","even",
    "take","made","come","going","know","think","people"
])

analyzer = SentimentIntensityAnalyzer()

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-z\s]", "", text)
    return text

def predict_news_trends(news_df):
    """Predict which news topics are trending"""
    predictions = []

    for topic in news_df["topic"].unique():
        topic_df   = news_df[news_df["topic"] == topic]
        article_count = len(topic_df)

        # Calculate average sentiment
        scores = []
        for title in topic_df["title"]:
            score = analyzer.polarity_scores(str(title))["compound"]
            scores.append(score)

        avg_sentiment = np.mean(scores) if scores else 0

        # Count positive vs negative
        positive = sum(1 for s in scores if s > 0.05)
        negative = sum(1 for s in scores if s < -0.05)
        neutral  = article_count - positive - negative

        # Calculate trend score
        trend_score = article_count * (1 + avg_sentiment)

        # Classify trend status
        if trend_score > 25:
            status     = "🔥 Hot"
            prediction = "Will trend more in next 24 hours"
            color      = "red"
        elif trend_score > 15:
            status     = "📈 Rising"
            prediction = "Growing interest detected"
            color      = "orange"
        elif trend_score > 8:
            status     = "😐 Stable"
            prediction = "Steady coverage expected"
            color      = "gray"
        else:
            status     = "📉 Cooling"
            prediction = "Interest declining"
            color      = "blue"

        predictions.append({
            "Topic"          : topic.capitalize(),
            "Articles"       : article_count,
            "Positive News"  : positive,
            "Negative News"  : negative,
            "Neutral News"   : neutral,
            "Avg Sentiment"  : round(avg_sentiment, 2),
            "Trend Score"    : round(trend_score, 2),
            "Status"         : status,
            "Prediction"     : prediction
        })

    df = pd.DataFrame(predictions)
    df = df.sort_values("Trend Score", ascending=False)
    df = df.reset_index(drop=True)
    df.index = df.index + 1  # Start from 1 not 0
    return df

def predict_youtube_trends(youtube_df):
    """Predict which YouTube videos are trending strongest"""
    if youtube_df is None or len(youtube_df) == 0:
        return pd.DataFrame()

    df = youtube_df.copy()

    # Engagement rate = (likes + comments) / views
    df["engagement_rate"] = (
        (df["likes"] + df["comments"]) / df["views"].replace(0, 1)
    ) * 100

    # Trend score based on views + engagement
    max_views      = df["views"].max()
    df["trend_score"] = (
        (df["views"] / max_views * 70) +
        (df["engagement_rate"] * 30)
    )

    # Classify
    def classify(score):
        if score > 60:   return "🔥 Viral"
        elif score > 40: return "📈 Trending"
        elif score > 20: return "😐 Stable"
        else:            return "📉 Fading"

    df["Status"] = df["trend_score"].apply(classify)

    result = df[[
        "title","channel","views",
        "likes","engagement_rate",
        "trend_score","Status"
    ]].copy()

    result["views"]           = result["views"].apply(
        lambda x: f"{x:,}")
    result["likes"]           = result["likes"].apply(
        lambda x: f"{x:,}")
    result["engagement_rate"] = result["engagement_rate"].apply(
        lambda x: f"{x:.2f}%")
    result["trend_score"]     = result["trend_score"].apply(
        lambda x: f"{x:.1f}")

    result.columns = [
        "Title","Channel","Views","Likes",
        "Engagement Rate","Trend Score","Status"
    ]

    return result.head(15)

def get_rising_keywords(df):
    """Find keywords gaining momentum"""
    all_words = []

    for title in df["title"]:
        cleaned = clean_text(title)
        words   = [
            w for w in cleaned.split()
            if w not in STOPWORDS and len(w) > 4
        ]
        all_words.extend(words)

    word_counts = Counter(all_words)
    top_words   = word_counts.most_common(15)

    rising = []
    for word, count in top_words:
        if count >= 2:
            rising.append({
                "Keyword" : word,
                "Mentions": count,
                "Momentum": "🔥 Hot"    if count > 8
                            else "📈 Rising" if count > 4
                            else "➡️ Steady"
            })

    return pd.DataFrame(rising)