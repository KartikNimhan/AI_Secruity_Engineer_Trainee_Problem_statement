"""Task 1: fetch books from the Open Library Search API, store in SQLite, display them.

Usage: python 01_API_Data_Retrieval_and_Storage.py "search words" [limit]
"""
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"
# Open Library asks clients to identify themselves with a descriptive User-Agent.
HEADERS = {"User-Agent": "BooksAssignment/1.0 (student project)"}


def fetch_books(query, limit=20):
    params = {
        "q": query,
        "limit": limit,
        # NOTE: these field names are from my memory of the API, not verified live.
        "fields": "title,author_name,first_publish_year",
    }
    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.json().get("docs", [])


def normalize(doc):
    """Turn one API record into (title, author, publication_year)."""
    authors = doc.get("author_name")
    author = ", ".join(authors) if isinstance(authors, list) else authors
    return doc.get("title"), author, doc.get("first_publish_year")


def init_db(conn):
    conn.execute(
        """CREATE TABLE IF NOT EXISTS books (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               author TEXT,
               publication_year INTEGER
           )"""
    )
    # A plain UNIQUE constraint treats NULLs as different, so use an expression index.
    conn.execute(
        """CREATE UNIQUE INDEX IF NOT EXISTS idx_books_unique
           ON books (title, COALESCE(author, ''), COALESCE(publication_year, 0))"""
    )


def store_books(conn, docs):
    rows = [r for r in map(normalize, docs) if r[0]]  # skip records without a title
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, publication_year) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()
    return conn.total_changes - before


def display_books(conn):
    print(f"{'ID':<4} {'Title':<40} {'Author':<30} {'Year':<6}")
    print("-" * 82)
    for id_, title, author, year in conn.execute(
        "SELECT id, title, author, publication_year FROM books ORDER BY id"
    ):
        print(f"{id_:<4} {title[:39]:<40} {str(author)[:29]:<30} {str(year):<6}")


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else "python programming"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    try:
        docs = fetch_books(query, limit)
    except requests.RequestException as e:
        sys.exit(f"API request failed: {e}")
    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        n = store_books(conn, docs)
        print(f"Fetched {len(docs)} records, newly stored {n}.\n")
        display_books(conn)


if __name__ == "__main__":
    main()
