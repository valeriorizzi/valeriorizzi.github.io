import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

GOODREADS_USER_ID = "28031214-valerio-rizzi"  
GOODREADS_SHELF = "read"
OUT_PATH = Path("_data/books.json")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
}


def fetch_books():
    if not GOODREADS_USER_ID or GOODREADS_USER_ID == "YOUR_GOODREADS_USER_ID":
        print("ERROR: Set GOODREADS_USER_ID in scripts/fetch_goodreads.py.", file=sys.stderr)
        sys.exit(1)

    books = []
    seen_links = set()

    for page in range(1, 20):
        url = (
            f"https://www.goodreads.com/review/list_rss/{GOODREADS_USER_ID}"
            f"?shelf={GOODREADS_SHELF}&per_page=100&page={page}"
        )
        req = urllib.request.Request(url, headers=HEADERS)

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                xml_bytes = resp.read()
        except Exception as exc:
            print(f"ERROR fetching page {page}: {exc}", file=sys.stderr)
            if page == 1:
                sys.exit(1)
            break

        try:
            root = ET.fromstring(xml_bytes)
        except ET.ParseError as exc:
            print(
                f"ERROR parsing XML on page {page} (Goodreads may have returned HTML): {exc}",
                file=sys.stderr,
            )
            if page == 1:
                sys.exit(1)
            break

        items = root.findall("./channel/item")
        if not items:
            break

        added_this_page = 0
        for item in items:
            def text(tag):
                el = item.find(tag)
                return el.text.strip() if el is not None and el.text else ""

            link = text("link")
            if link in seen_links:
                continue
            seen_links.add(link)

            cover = (
                text("book_large_image_url")
                or text("book_medium_image_url")
                or text("book_image_url")
            )
            date_added = text("user_read_at") or text("user_date_added") or text("pubDate")

            books.append({
                "title": text("title"),
                "author": text("author_name"),
                "link": link,
                "coverUrl": cover,
                "published": text("book_published"),
                "avgRating": text("average_rating"),
                "userRating": text("user_rating"),
                "dateAdded": date_added,
            })
            added_this_page += 1

        print(f"Page {page}: fetched {added_this_page} books (total {len(books)})")
        if added_this_page == 0:
            break
        time.sleep(1)

    if not books:
        print("ERROR: 0 books fetched. Keeping existing _data/books.json untouched.", file=sys.stderr)
        sys.exit(1)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(books, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Successfully wrote {len(books)} books to {OUT_PATH}")


if __name__ == "__main__":
    fetch_books()
