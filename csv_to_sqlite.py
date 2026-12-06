"""Task 3: import users (name, email) from a CSV into SQLite."""
import csv
import sqlite3
import sys
from pathlib import Path

DB_PATH = "users.db"
SAMPLE_CSV = Path(__file__).with_name("sample_users.csv")


def init_db(conn):
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL,
               email TEXT NOT NULL UNIQUE
           )"""
    )


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = {"name", "email"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required column(s): {sorted(missing)}")
        for row in reader:
            name, email = row["name"].strip(), row["email"].strip().lower()
            if name and email:
                yield name, email


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else SAMPLE_CSV
    if path == SAMPLE_CSV:
        print(f"Using sample data from {SAMPLE_CSV.name}.")
        db_path = "sample_users.db"
    else:
        db_path = DB_PATH
    try:
        rows = list(read_csv(path))
    except (OSError, ValueError) as e:
        sys.exit(f"Error: {e}")
    with sqlite3.connect(db_path) as conn:
        init_db(conn)
        before = conn.total_changes
        conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", rows)
        inserted = conn.total_changes - before
        print(f"Read {len(rows)} rows, inserted {inserted}, skipped {len(rows) - inserted} duplicates.")
        for r in conn.execute("SELECT id, name, email FROM users"):
            print(r)


if __name__ == "__main__":
    main()
