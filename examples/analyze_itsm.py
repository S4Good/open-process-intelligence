from pathlib import Path

import pandas as pd

from opi.analytics import (
    analyze_bottlenecks,
    analyze_performance,
    discover_variants,
)
from opi.discovery import discover_process

ROOT = Path(__file__).resolve().parents[1]
EVENT_LOG = ROOT / "data" / "curated" / "event_log.parquet"


def main() -> None:
    data = pd.read_parquet(EVENT_LOG)

    graph = discover_process(data)
    variants = discover_variants(data)
    performance = analyze_performance(data)
    bottlenecks = analyze_bottlenecks(data)

    print("\n=== OPEN PROCESS INTELLIGENCE ===")
    print("Enterprise ITSM Analysis")

    print("\n=== PROCESS OVERVIEW ===")
    print(f"Cases: {graph.case_count:,}")
    print(f"Events: {graph.event_count:,}")
    print(f"Activities: {graph.activity_count}")
    print(f"Variants: {len(variants)}")

    print("\n=== PROCESS PERFORMANCE ===")
    print(f"Average duration: {performance.mean_seconds / 3600:.2f} hours")
    print(f"Median duration: {performance.median_seconds / 3600:.2f} hours")
    print(f"P95 duration: {performance.p95_seconds / 3600:.2f} hours")

    print("\n=== PROCESS VARIANTS ===")
    for variant in variants[:5]:
        sequence = " -> ".join(variant.activities)
        print(f"{sequence}")
        print(f"Cases: {variant.case_count:,} ({variant.percentage:.2f}%)")

    print("\n=== POTENTIAL BOTTLENECKS ===")
    for item in bottlenecks:
        print(f"{item.source_activity} -> {item.target_activity}")
        print(f"Average duration: {item.mean_seconds / 3600:.2f} hours")
        print(f"Frequency: {item.frequency:,}")
        print()


if __name__ == "__main__":
    main()
