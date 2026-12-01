#!/usr/bin/env python3
"""Authorized, polite same-domain website content archiver."""
import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

import requests
import trafilatura
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
HEADERS = {"User-Agent": "Daily24ExpressContentArchive/1.0 (authorized archival; contact site owner)"}

def clean_url(url):
    url, _ = urldefrag(url)
    return url.rstrip("/")

def same_domain(url, domain):
    host = (urlparse(url).hostname or "").lower()
    return host == domain or host.endswith("." + domain)

def get_sitemaps(session, base):
    robots_url = urljoin(base, "/robots.txt")
    urls = []
    try:
        r = session.get(robots_url, timeout=20)
        if r.ok:
            for line in r.text.splitlines():
                if line.lower().startswith("sitemap:"):
                    urls.append(line.split(":", 1)[1].strip())
    except requests.RequestException:
        pass
    urls += [urljoin(base, "/sitemap.xml"), urljoin(base, "/sitemap_index.xml")]
    return list(dict.fromkeys(urls))

def sitemap_urls(session, sitemap, domain, seen=None):
    seen = seen or set()
    sitemap = clean_url(sitemap)
    if sitemap in seen:
        return []
    seen.add(sitemap)
    try:
        r = session.get(sitemap, timeout=30)
        r.raise_for_status()
        root = ET.fromstring(r.content)
    except Exception:
        return []
    found = []
    for node in root.iter():
        if node.tag.lower().endswith("}loc") or node.tag.lower() == "loc":
            loc = (node.text or "").strip()
            if not loc:
                continue
            if loc.lower().endswith(".xml") and same_domain(loc, domain):
                found.extend(sitemap_urls(session, loc, domain, seen))
            elif same_domain(loc, domain):
                found.append(clean_url(loc))
    return found

def robots_parser(session, base):
    rp = RobotFileParser()
    rp.set_url(urljoin(base, "/robots.txt"))
    try:
        r = session.get(rp.url, timeout=20)
        if r.ok:
            rp.parse(r.text.splitlines())
        else:
            rp.parse([])
    except requests.RequestException:
        rp.parse([])
    return rp

def text_meta(soup, selectors):
    for selector in selectors:
        node = soup.select_one(selector)
        if node:
            value = node.get("content") if node.name == "meta" else node.get_text(" ", strip=True)
            if value:
                return value.strip()
    return ""

def archive(args):
    base = args.base_url.rstrip("/")
    domain = (urlparse(base).hostname or "").lower()
    session = requests.Session()
    session.headers.update(HEADERS)
    rp = robots_parser(session, base)

    urls = []
    for sm in get_sitemaps(session, base):
        urls.extend(sitemap_urls(session, sm, domain))
    urls = list(dict.fromkeys(urls))
    if not urls:
        urls = [base]
    urls = urls[:args.max_pages]

    out = []
    image_dir = ROOT / "images" / "article-images"
    image_dir.mkdir(parents=True, exist_ok=True)

    for i, url in enumerate(urls, 1):
        if not rp.can_fetch(HEADERS["User-Agent"], url):
            print(f"[{i}/{len(urls)}] skipped by robots.txt: {url}")
            continue
        try:
            response = session.get(url, timeout=30)
            response.raise_for_status()
            if "text/html" not in response.headers.get("Content-Type", ""):
                continue
            soup = BeautifulSoup(response.text, "html.parser")
            title = text_meta(soup, ['meta[property="og:title"]', 'meta[name="twitter:title"]', "h1", "title"])
            published = text_meta(soup, ['meta[property="article:published_time"]', 'meta[name="date"]', 'time[datetime]'])
            author = text_meta(soup, ['meta[name="author"]', 'meta[property="article:author"]', '[rel="author"]'])
            category = text_meta(soup, ['meta[property="article:section"]'])
            description = text_meta(soup, ['meta[name="description"]', 'meta[property="og:description"]'])
            downloaded = trafilatura.extract(response.text, include_comments=False, include_tables=True)
            image_url = text_meta(soup, ['meta[property="og:image"]', 'meta[name="twitter:image"]'])
            image_path = ""
            if args.download_images and image_url:
                image_url = urljoin(url, image_url)
                if same_domain(image_url, domain):
                    try:
                        ir = session.get(image_url, timeout=30)
                        ir.raise_for_status()
                        ext = Path(urlparse(image_url).path).suffix or ".jpg"
                        name = hashlib.sha256(image_url.encode()).hexdigest()[:20] + ext
                        (image_dir / name).write_bytes(ir.content)
                        image_path = f"images/article-images/{name}"
                    except requests.RequestException:
                        pass
            out.append({
                "url": url, "title": title, "published_at": published,
                "author": author, "category": category, "description": description,
                "content": downloaded or "", "image_url": image_url,
                "image_file": image_path
            })
            print(f"[{i}/{len(urls)}] archived: {title or url}")
        except requests.RequestException as exc:
            print(f"[{i}/{len(urls)}] failed: {url} ({exc})")
        time.sleep(args.delay)

    (ROOT / "data" / "articles.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    categories = sorted({a["category"] for a in out if a["category"]})
    authors = sorted({a["author"] for a in out if a["author"]})
    (ROOT / "data" / "categories.json").write_text(
        json.dumps(categories, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (ROOT / "data" / "authors.json").write_text(
        json.dumps(authors, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Done. Saved {len(out)} pages to data/articles.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--max-pages", type=int, default=100)
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--download-images", action="store_true")
    archive(parser.parse_args())
