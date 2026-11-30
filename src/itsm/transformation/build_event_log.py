from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
DATABASE = ROOT / "data" / "raw" / "itsm_source.duckdb"
QUERY = ROOT / "sql" / "transformations" / "build_event_log.sql"
OUTPUT = ROOT / "data" / "curated" / "event_log.parquet"


def build_event_log() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(DATABASE), read_only=True) as con:
        query = QUERY.read_text(encoding="utf-8")
        events = con.execute(query).fetchdf()

    events.to_parquet(OUTPUT, index=False)

    print("Event log generated successfully.")
    print(f"Cases: {events['case_id'].nunique():,}")
    print(f"Events: {len(events):,}")
    print(f"Activities: {events['activity'].nunique()}")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    build_event_log()
