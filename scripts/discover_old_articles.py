
import requests
import json
import time
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

BASE = "https://daily24express.com"

categories = [
    "national", "country", "city", "politics",
    "international", "economics", "entertainment",
    "sports", "opinion", "career", "lifestyle"
]

session = requests.Session()
session.headers.update({
    "User-Agent": "Daily24ExpressContentCollector/1.0"
})

all_articles = {}

for category in categories:
    print(f"\nChecking category: {category}")

    for page in range(2, 11):
        url = f"{BASE}/category/{category}?page={page}"

        try:
            response = session.get(url, timeout=20)

            if response.status_code != 200:
                print(f"Page {page}: HTTP {response.status_code}")
                break

            soup = BeautifulSoup(response.text, "html.parser")
            found = set()

            for link in soup.find_all("a", href=True):
                article_url = urljoin(BASE, link["href"])
                path = urlparse(article_url).path.rstrip("/")

                if (
                    urlparse(article_url).netloc == "daily24express.com"
                    and path.startswith("/news/")
                    and len(path.split("/")) >= 4
                ):
                    found.add(article_url)

            if not found:
                print(f"Page {page}: No article links found")
            else:
                print(f"Page {page}: {len(found)} article links found")

            for article_url in found:
                all_articles[article_url] = category

            time.sleep(1)

        except requests.RequestException as error:
            print(f"Error on page {page}: {error}")
            break

output = Path("data/discovered_article_urls.json")

with open(output, "w", encoding="utf-8") as f:
    json.dump(
        [
            {"url": url, "category": category}
            for url, category in sorted(all_articles.items())
        ],
        f,
        ensure_ascii=False,
        indent=2
    )

print("\nDiscovery completed!")
print("Unique article URLs found:", len(all_articles))
print("Saved to:", output)
