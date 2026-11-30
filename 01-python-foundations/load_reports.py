import sqlite3
import json
from pathlib import Path

def create_table(cursor: sqlite3.Cursor) -> None:
    cursor.execute("""
         CREATE TABLE IF NOT EXISTS files(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            word_count INTEGER NOT NULL
        )
    """)
    cursor.execute("""
         CREATE TABLE IF NOT EXISTS keywords(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER NOT NULL,
            keyword TEXT NOT NULL,
            rank INTEGER NOT NULL,
            FOREIGN KEY (file_id) REFERENCES files(id)
        )
    """)

def load_data(cursor: sqlite3.Cursor, report_path: Path) -> None:
    data = json.loads(report_path.read_text(encoding="utf-8"))

    for entry in data:
        cursor.execute(
            "INSERT INTO files (filename, word_count) VALUES (?, ?)",
            (entry["filename"], entry["word_count"]),
        )
        file_id = cursor.lastrowid

        for rank, keyword in enumerate(entry["top_keywords"], start=1):
            cursor.execute(
                "INSERT INTO keywords (file_id, keyword, rank) VALUES (?, ?, ?)",
                (file_id, keyword, rank),
            )

def main() -> None:
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()
    create_table(cursor)
    load_data(cursor, Path("report.json"))
    conn.commit()
    conn.close()
    print("Data loaded successfully into reports.db")

if __name__ == "__main__":
    main()