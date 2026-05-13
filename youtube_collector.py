import requests
import pandas as pd
import os

def fetch_youtube_trending(api_key, region_code="IN", max_results=50):
    print("Fetching YouTube trending videos...")

    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part"        : "snippet,statistics",
        "chart"       : "mostPopular",
        "regionCode"  : region_code,  # IN = India
        "maxResults"  : max_results,
        "key"         : api_key
    }

    try:
        response = requests.get(url, params=params)
        data     = response.json()

        if "error" in data:
            print(f"API Error: {data['error']['message']}")
            return pd.DataFrame()

        videos = []
        for video in data.get("items", []):
            snippet    = video["snippet"]
            statistics = video.get("statistics", {})

            videos.append({
                "source"      : "youtube",
                "title"       : snippet.get("title", ""),
                "channel"     : snippet.get("channelTitle", ""),
                "category"    : snippet.get("categoryId", ""),
                "description" : snippet.get("description", "")[:200],
                "views"       : int(statistics.get("viewCount",    0)),
                "likes"       : int(statistics.get("likeCount",    0)),
                "comments"    : int(statistics.get("commentCount", 0)),
                "published"   : snippet.get("publishedAt", ""),
                "video_id"    : video["id"]
            })

        df = pd.DataFrame(videos)
        os.makedirs("data", exist_ok=True)
        df.to_csv("data/youtube_trending.csv", index=False)
        print(f"Saved {len(df)} trending YouTube videos!")
        return df

    except Exception as e:
        print(f"Error fetching YouTube data: {e}")
        return pd.DataFrame()

def fetch_youtube_search(api_key, keyword, max_results=20):
    print(f"Searching YouTube for '{keyword}'...")

    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part"      : "snippet",
        "q"         : keyword,
        "type"      : "video",
        "order"     : "viewCount",
        "maxResults": max_results,
        "key"       : api_key
    }

    try:
        response = requests.get(url, params=params)
        data     = response.json()

        if "error" in data:
            print(f"API Error: {data['error']['message']}")
            return pd.DataFrame()

        videos = []
        for item in data.get("items", []):
            snippet = item["snippet"]
            videos.append({
                "source"   : "youtube_search",
                "title"    : snippet.get("title", ""),
                "channel"  : snippet.get("channelTitle", ""),
                "keyword"  : keyword,
                "published": snippet.get("publishedAt", ""),
                "video_id" : item["id"].get("videoId", "")
            })

        return pd.DataFrame(videos)

    except Exception as e:
        print(f"Error: {e}")
        return pd.DataFrame()