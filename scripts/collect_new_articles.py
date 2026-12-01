
import json
import time
import requests
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse

DATA = Path("data")
INPUT = DATA / "new_article_urls.json"
OUTPUT = DATA / "new_articles.json"
FAILED = DATA / "failed_articles.json"

with open(INPUT, encoding="utf-8") as f:
    candidates = json.load(f)

with open(DATA / "news_articles.json", encoding="utf-8") as f:
    existing = json.load(f)

existing_urls = {
    x.get("url", "").rstrip("/")
    for x in existing
}

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (compatible; AuthorizedContentArchive/1.0)"
})

collected = []
failed = []

for i, item in enumerate(candidates, 1):
    url = item.get("url", "").rstrip("/")

    if url in existing_urls:
        continue

    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.netloc != "daily24express.com":
        failed.append({"url": url, "reason": "Invalid domain"})
        continue

    try:
        response = session.get(url, timeout=25)

        if response.status_code != 200:
            failed.append({
                "url": url,
                "reason": f"HTTP {response.status_code}"
            })
            print(f"[{i}] HTTP {response.status_code}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")

        def meta_value(*keys):
            for key in keys:
                tag = soup.find("meta", attrs={"property": key})
                if not tag:
                    tag = soup.find("meta", attrs={"name": key})
                if tag and tag.get("content"):
                    return tag["content"].strip()
            return ""

        title_tag = soup.find("h1")
        title = (
            title_tag.get_text(" ", strip=True)
            if title_tag else meta_value("og:title")
        )

        image_url = meta_value("og:image", "twitter:image")
        author = meta_value("author", "article:author")
        published = meta_value(
            "article:published_time", "datePublished"
        )

        article = soup.find("article")

        if not article:
            for selector in [
                ".article-content",
                ".post-content",
                ".entry-content",
                ".news-content"
            ]:
                article = soup.select_one(selector)
                if article:
                    break

        if not article:
            failed.append({
                "url": url,
                "reason": "Article content container not found"
            })
            print(f"[{i}] Content not found")
            continue

        for tag in article.select(
            "script, style, nav, footer, header, "
            "aside, .advertisement, .social-share"
        ):
            tag.decompose()

        content = article.get_text("\n", strip=True)

        if not title or len(content) < 100:
            failed.append({
                "url": url,
                "reason": "Insufficient article content"
            })
            print(f"[{i}] Insufficient content")
            continue

        collected.append({
            "title": title,
            "url": url,
            "category": item.get("category", ""),
            "author": author,
            "published_at": published,
            "image_url": image_url,
            "content": content
        })

        print(f"[{i}/{len(candidates)}] Saved: {title[:65]}")

    except requests.RequestException as error:
        failed.append({"url": url, "reason": str(error)})
        print(f"[{i}] Request failed")

    time.sleep(1)

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(collected, f, ensure_ascii=False, indent=2)

with open(FAILED, "w", encoding="utf-8") as f:
    json.dump(failed, f, ensure_ascii=False, indent=2)

print("\n========== COLLECTION REPORT ==========")
print("Candidate URLs:", len(candidates))
print("Successfully collected:", len(collected))
print("Failed or incomplete:", len(failed))
print("Saved:", OUTPUT)
print("Failed URLs:", FAILED)
