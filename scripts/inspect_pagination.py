
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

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

for category in categories:
    url = f"{BASE}/category/{category}"

    try:
        response = session.get(url, timeout=20)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        print(f"\nCATEGORY: {category}")
        print("Status:", response.status_code)

        found = set()

        for link in soup.find_all("a", href=True):
            href = link["href"]
            text = link.get_text(" ", strip=True)
            full_url = urljoin(url, href)

            if (
                "page=" in href.lower()
                or "/page/" in href.lower()
                or "next" in text.lower()
                or "পরবর্তী" in text
                or "older" in text.lower()
            ):
                found.add((text, full_url))

        if found:
            for text, link in sorted(found):
                print("Pagination:", text, "|", link)
        else:
            print("No obvious pagination link found.")

    except requests.RequestException as error:
        print("Error:", error)
