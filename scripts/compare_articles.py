
import json
from pathlib import Path

existing_file = Path("data/news_articles.json")
discovered_file = Path("data/discovered_article_urls.json")

with open(existing_file, encoding="utf-8") as f:
    existing = json.load(f)

with open(discovered_file, encoding="utf-8") as f:
    discovered = json.load(f)

existing_urls = {
    item.get("url", "").rstrip("/")
    for item in existing
}

new_articles = [
    item for item in discovered
    if item.get("url", "").rstrip("/") not in existing_urls
]

output = Path("data/new_article_urls.json")

with open(output, "w", encoding="utf-8") as f:
    json.dump(new_articles, f, ensure_ascii=False, indent=2)

print("Existing articles:", len(existing))
print("Discovered URLs:", len(discovered))
print("New URLs:", len(new_articles))
print("Saved to:", output)

for item in new_articles[:15]:
    print(item["category"], "|", item["url"])
