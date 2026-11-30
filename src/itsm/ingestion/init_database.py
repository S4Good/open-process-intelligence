from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
DATABASE = ROOT / "data" / "raw" / "itsm_source.duckdb"
SCHEMA = ROOT / "sql" / "schemas" / "001_source_schema.sql"


def initialize_database() -> None:
    DATABASE.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(DATABASE)) as connection:
        connection.execute(SCHEMA.read_text(encoding="utf-8"))
        tables = connection.execute("SHOW TABLES").fetchall()

    print(f"Database initialized: {DATABASE}")
    print(f"Tables created: {len(tables)}")

    for table in tables:
        print(f"  - {table[0]}")


if __name__ == "__main__":
    initialize_database()
