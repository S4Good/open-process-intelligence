import json
from pathlib import Path

import pandas as pd

from opi.analytics.report import generate_report

ROOT = Path(__file__).resolve().parents[1]
EVENT_LOG = ROOT / "data" / "curated" / "event_log.parquet"
OUTPUT = ROOT / "reports" / "itsm_analysis.json"


def main() -> None:
    data = pd.read_parquet(EVENT_LOG)

    report = generate_report(data)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(report, indent=2, allow_nan=False),
        encoding="utf-8",
    )

    print("OPI report generated successfully.")
    print(f"Cases: {report['overview']['case_count']:,}")
    print(f"Events: {report['overview']['event_count']:,}")
    print(f"Variants: {report['overview']['variant_count']}")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
