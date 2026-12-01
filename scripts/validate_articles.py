
import json
from pathlib import Path

source = Path("data/all_articles.json")

with open(source, encoding="utf-8") as f:
    articles = json.load(f)

total = len(articles)
empty_title = []
short_content = []
missing_author = 0
missing_date = 0
missing_image = 0

for article in articles:
    title = article.get("title", "").strip()
    content = article.get("content", "").strip()

    if not title:
        empty_title.append(article.get("url"))

    if len(content) < 100:
        short_content.append(article.get("url"))

    if not article.get("author"):
        missing_author += 1

    if not article.get("published_at"):
        missing_date += 1

    if not article.get("image_url"):
        missing_image += 1

print("\n======= DATA VALIDATION REPORT =======")
print("Total records:", total)
print("Missing titles:", len(empty_title))
print("Short or empty content:", len(short_content))
print("Missing authors:", missing_author)
print("Missing publication dates:", missing_date)
print("Missing image URLs:", missing_image)

report = {
    "total_records": total,
    "missing_titles": empty_title,
    "short_content_urls": short_content,
    "missing_authors": missing_author,
    "missing_dates": missing_date,
    "missing_images": missing_image
}

Path("data/validation_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\nReport saved: data/validation_report.json")
