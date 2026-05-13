import requests
api_key = "95ff858525304b5290e760dc72c3ab40"
url = "https://newsapi.org/v2/everything"
params = {"q": "technology", "language": "en", "pageSize": 3, "apiKey": api_key}
response = requests.get(url, params=params)
data = response.json()
for article in data["articles"]:
    print(article["title"])