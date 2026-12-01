# Daily24Express Content Archive

A starter repository for archiving Daily24Express website content with the site owner's authorization.

## What it collects
- Article URLs, titles, publication dates, authors, categories and tags
- Main article text where extractable
- Article image files hosted on the same website (optional)
- Website sitemap and crawl metadata

## Important
Only run this archive against a website you own or are explicitly authorized to archive. Confirm the scope of permission covers article text, images, and redistribution/storage. The crawler uses the site's `robots.txt`, applies a delay between requests, and stays on the configured domain. It does not bypass logins, paywalls, CAPTCHAs, or access controls.

## Setup (Windows 11)
1. Install Python 3.10 or newer.
2. Extract this repository.
3. Open Command Prompt in this folder.
4. Create and activate a virtual environment:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

5. Run a small test first:

   ```bash
   python scripts/archive_site.py --base-url https://daily24express.com --max-pages 20
   ```

6. If the test is correct, increase the limit:

   ```bash
   python scripts/archive_site.py --base-url https://daily24express.com --max-pages 1000 --download-images
   ```

The crawler discovers URLs from `robots.txt` sitemap declarations and common sitemap locations. It records results in `data/articles.json` and `data/categories.json`; downloaded images go into `images/article-images/`.

## GitHub
Create a new repository named `daily24express-content-archive`, then upload the extracted folder or use:

```bash
git init
git add .
git commit -m "Add Daily24Express content archive"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/daily24express-content-archive.git
git push -u origin main
```

Do not commit credentials, private admin exports, or content you are not authorized to redistribute.
