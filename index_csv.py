import argparse
import csv
import sqlite3
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Load CSV into SQLite with indexes")
    parser.add_argument("db_path", help="SQLite output path")
    parser.add_argument("table", help="Target table name")
    parser.add_argument("csv_path", help="Source CSV path")
    parser.add_argument("--index-col", help="Optional column to index")
    args = parser.parse_args()

    with open(args.csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        cols = next(reader)
        rows = list(reader)

    safe_cols = [c.strip().replace(" ", "_") or f"col_{i}" for i, c in enumerate(cols)]
    con = sqlite3.connect(args.db_path)
    cur = con.cursor()
    col_defs = ", ".join(f'"{c}" TEXT' for c in safe_cols)
    cur.execute(f'DROP TABLE IF EXISTS "{args.table}"')
    cur.execute(f'CREATE TABLE "{args.table}" ({col_defs})')

    placeholders = ", ".join("?" for _ in safe_cols)
    cur.executemany(f'INSERT INTO "{args.table}" VALUES ({placeholders})', rows)

    if args.index_col and args.index_col in safe_cols:
        cur.execute(f'CREATE INDEX IF NOT EXISTS "idx_{args.table}_{args.index_col}" ON "{args.table}" ("{args.index_col}")')

    con.commit()
    con.close()
    print(f"Loaded {len(rows)} rows into {Path(args.db_path).name}.{args.table}")


if __name__ == "__main__":
    main()
