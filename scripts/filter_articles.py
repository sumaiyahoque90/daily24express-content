
import json
from pathlib import Path
from urllib.parse import urlparse

source = Path("data/articles.json")
output = Path("data/news_articles.json")

with open(source, "r", encoding="utf-8") as f:
    articles = json.load(f)

news = [
    article for article in articles
    if urlparse(article.get("url", "")).path.startswith("/news/")
]

with open(output, "w", encoding="utf-8") as f:
    json.dump(news, f, ensure_ascii=False, indent=2)

print("Total collected pages:", len(articles))
print("Individual news articles:", len(news))
print("Saved to:", output)

for article in news:
    print("-", article.get("title"))
