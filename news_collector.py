import requests
import pandas as pd
import os

def fetch_news_data(api_key, topics=["technology","AI","india"]):
    all_articles = []
    base_url = "https://newsapi.org/v2/everything"

    for topic in topics:
        print(f"Fetching news about '{topic}'...")
        try:
            params = {
                "q"       : topic,
                "language": "en",
                "sortBy"  : "popularity",
                "pageSize": 30,
                "apiKey"  : api_key
            }
            response = requests.get(base_url, params=params)
            data = response.json()

            print(f"API Response for {topic}: {data['status']}")

            if data["status"] == "ok":
                for article in data["articles"]:
                    if article["title"]:
                        all_articles.append({
                            "source"   : "news",
                            "title"    : article["title"],
                            "text"     : article["description"] or "",
                            "topic"    : topic,
                            "publisher": article["source"]["name"],
                            "url"      : article["url"],
                            "created"  : article["publishedAt"]
                        })
        except Exception as e:
            print(f"Error: {e}")

    if not all_articles:
        print("No articles found!")
        return pd.DataFrame()



    df = pd.DataFrame(all_articles)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/news_articles.csv", index=False)
    print(f"Saved {len(df)} articles!")
    return df