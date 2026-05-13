import pandas as pd
from collections import Counter
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import nltk
import re

nltk.download("stopwords", quiet=True)
from nltk.corpus import stopwords

STOPWORDS = set(stopwords.words("english"))
STOPWORDS.update(["says","said","new","one","two","like","just","also",
                   "will","get","make","want","year","time","day","news"])

analyzer = SentimentIntensityAnalyzer()

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-z\s]", "", text)
    return text

def get_sentiment(text):
    score = analyzer.polarity_scores(str(text))["compound"]
    if score > 0.05:    return "Positive"
    elif score < -0.05: return "Negative"
    else:               return "Neutral"

def extract_keywords(texts, top_n=20):
    all_words = []
    for text in texts:
        cleaned = clean_text(text)
        words = [w for w in cleaned.split()
                 if w not in STOPWORDS and len(w) > 3]
        all_words.extend(words)
    return Counter(all_words).most_common(top_n)

def analyze_trends(reddit_df=None, news_df=None):
    results = {}
    all_titles = []

    if reddit_df is not None and len(reddit_df) > 0:
        all_titles.extend(reddit_df["title"].tolist())
        reddit_df["sentiment"] = reddit_df["title"].apply(get_sentiment)
        results["reddit"] = reddit_df

    if news_df is not None and len(news_df) > 0:
        all_titles.extend(news_df["title"].tolist())
        news_df["sentiment"] = news_df["title"].apply(get_sentiment)
        results["news"] = news_df

    results["top_keywords"]      = extract_keywords(all_titles, top_n=20)
    results["sentiment_counts"]  = Counter(
        [get_sentiment(t) for t in all_titles]
    )
    return results