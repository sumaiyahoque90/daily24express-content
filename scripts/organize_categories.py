
import json
import re
from pathlib import Path
from collections import defaultdict

INPUT_FILE = Path("data/all_articles.json")
OUTPUT_DIR = Path("data/by_category")

def get_category(article):
    # First, use the category field if available
    category = article.get("category")

    if category:
        return str(category).strip().lower().replace(" ", "_")

    # Otherwise, extract category from the article URL
    url = article.get("url", "")
    match = re.search(r"/news/([^/]+)/", url)

    if match:
        return match.group(1).lower()

    return "uncategorized"


def main():
    if not INPUT_FILE.exists():
        print("Error: all_articles.json not found!")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        articles = json.load(file)

    categories = defaultdict(list)

    for article in articles:
        category = get_category(article)
        categories[category].append(article)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n========== CATEGORY ORGANIZATION REPORT ==========")
    print("Total articles:", len(articles))
    print("Total categories:", len(categories))
    print()

    for category, category_articles in sorted(categories.items()):
        output_file = OUTPUT_DIR / f"{category}.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(category_articles, file, ensure_ascii=False, indent=4)

        print(f"{category}: {len(category_articles)} articles")

    print("\nSaved category files in:", OUTPUT_DIR)
    print("===================================================")


if __name__ == "__main__":
    main()
