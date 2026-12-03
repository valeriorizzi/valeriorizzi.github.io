import csv
import json
import sys
from pathlib import Path

CSV_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("goodreads_library_export.csv")
OUT_PATH = Path("_data/books.json")


def clean_isbn(raw):
    # Goodreads wraps ISBNs as ="978..." to prevent Excel formatting
    return raw.replace("=", "").replace('"', "").strip()


def convert():
    if not CSV_PATH.exists():
        print(f"ERROR: CSV file not found at {CSV_PATH}", file=sys.stderr)
        sys.exit(1)

    books = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("Exclusive Shelf") or "").strip().lower() != "read":
                continue

            book_id = (row.get("Book Id") or "").strip()
            isbn13 = clean_isbn(row.get("ISBN13") or "")
            isbn10 = clean_isbn(row.get("ISBN") or "")
            isbn = isbn13 or isbn10

            cover_url = (
                f"https://covers.openlibrary.org/b/isbn/{isbn}-M.jpg?default=false"
                if isbn
                else ""
            )

            date_added = (row.get("Date Read") or row.get("Date Added") or "").strip()
            if date_added:
                date_added = date_added.replace("/", "-")

            published = (
                row.get("Original Publication Year")
                or row.get("Year Published")
                or ""
            ).strip()

            books.append({
                "title": (row.get("Title") or "").strip(),
                "author": (row.get("Author") or "").strip(),
                "link": f"https://www.goodreads.com/book/show/{book_id}" if book_id else "#",
                "coverUrl": cover_url,
                "published": published,
                "avgRating": (row.get("Average Rating") or "").strip(),
                "userRating": (row.get("My Rating") or "0").strip(),
                "dateAdded": date_added,
            })

    if not books:
        print("ERROR: No 'read' books found in CSV.", file=sys.stderr)
        sys.exit(1)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(books, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Successfully wrote {len(books)} books to {OUT_PATH}")


if __name__ == "__main__":
    convert()
