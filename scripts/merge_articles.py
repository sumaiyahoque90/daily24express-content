
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

DATA = Path("data")

def load_json(filename):
    with open(DATA / filename, encoding="utf-8") as f:
        return json.load(f)

def normalize_url(url):
    parts = urlsplit(url.strip())
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/"),
        parts.query,
        ""
    ))

existing = load_json("news_articles.json")
new = load_json("new_articles.json")

merged = {}
duplicates = 0
invalid = 0

for article in existing + new:
    url = article.get("url", "")

    if not url:
        invalid += 1
        continue

    key = normalize_url(url)

    if key in merged:
        duplicates += 1
        continue

    merged[key] = article

all_articles = list(merged.values())

output = DATA / "all_articles.json"

with open(output, "w", encoding="utf-8") as f:
    json.dump(all_articles, f, ensure_ascii=False, indent=2)

print("\n========== MERGE REPORT ==========")
print("Previously collected:", len(existing))
print("Newly extracted:", len(new))
print("Duplicates removed:", duplicates)
print("Invalid records skipped:", invalid)
print("Final unique articles:", len(all_articles))
print("Saved to:", output)