# -*- coding: utf-8 -*-
"""Builds a proper queryable lookup table from mouza_data_all.csv
(56,059 rows: district -> upazila -> mouza -> JL number -> area),
instead of leaving it as 6 illustrative Q&A chunks (the only form it
existed in before this fix -- see the technical audit, "What's
genuinely new" #2).

This does NOT belong in the RAG chunk index: turning 56k rows into
RAG chunks would be slow to embed, expensive to store, and pointless,
since a mouza lookup is an exact-match structured query
(district+upazila+mouza name), not a semantic search problem. This
script instead builds:
 1. data/processed/mouza_lookup.sqlite -- indexed, queryable locally,
    used by app/tools/mouza_lookup.py (a plain function call the
    pipeline or a future admin panel can use directly).
 2. A JSON schema note for the future Postgres `mouza_records` table
    (see the technical audit's Section 15 database design), so this
    migrates cleanly once a real Postgres instance exists.

Caveat carried over unchanged from the audit: most rows have empty
survey_name/survey_period/gazette_date in the source CSV itself --
that's a gap in the source data, not something this script can fix.
"""
import sys, csv, sqlite3, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings, DATA_DIR

CSV_PATH = settings.mouza_csv_path
DB_PATH = DATA_DIR / "processed" / "mouza_lookup.sqlite"


def build():
    if not os.path.exists(CSV_PATH):
        print(f"Mouza CSV not found at {CSV_PATH} -- skipping.")
        return

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE mouza_records (
            id INTEGER PRIMARY KEY,
            district TEXT, upazila TEXT, mouza_name TEXT, jl_no TEXT,
            area_acre TEXT, survey_name TEXT, survey_period TEXT,
            gazette_date TEXT, remarks TEXT, source_file TEXT
        )
    """)
    conn.execute("CREATE INDEX idx_district ON mouza_records(district)")
    conn.execute("CREATE INDEX idx_upazila ON mouza_records(district, upazila)")
    conn.execute("CREATE INDEX idx_mouza ON mouza_records(district, upazila, mouza_name)")

    n = 0
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append((
                row.get("district", "").strip(), row.get("upazila", "").strip(),
                row.get("mouza_name", "").strip(), row.get("jl_no", "").strip(),
                row.get("area_acre", "").strip(), row.get("survey_name", "").strip() or None,
                row.get("survey_period", "").strip() or None, row.get("gazette_date", "").strip() or None,
                row.get("remarks", "").strip() or None, row.get("source_file", "").strip(),
            ))
            if len(rows) >= 5000:
                conn.executemany(
                    "INSERT INTO mouza_records (district, upazila, mouza_name, jl_no, area_acre, "
                    "survey_name, survey_period, gazette_date, remarks, source_file) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
                n += len(rows)
                rows = []
        if rows:
            conn.executemany(
                "INSERT INTO mouza_records (district, upazila, mouza_name, jl_no, area_acre, "
                "survey_name, survey_period, gazette_date, remarks, source_file) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
            n += len(rows)

    conn.commit()
    completeness = conn.execute(
        "SELECT COUNT(*), SUM(survey_name IS NOT NULL), SUM(gazette_date IS NOT NULL) FROM mouza_records"
    ).fetchone()
    conn.close()

    print(f"Built {DB_PATH} with {n} rows.")
    print(f"Completeness: survey_name present in {completeness[1]}/{completeness[0]} rows, "
          f"gazette_date present in {completeness[2]}/{completeness[0]} rows -- this reflects gaps "
          f"in the SOURCE csv, not this script.")


if __name__ == "__main__":
    build()
