from dataclasses import asdict
from datetime import UTC, datetime

import pandas as pd

from opi.analytics.bottlenecks import analyze_bottlenecks
from opi.analytics.performance import analyze_performance
from opi.analytics.variants import discover_variants
from opi.discovery import discover_process


def generate_report(
    data: pd.DataFrame,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "event_timestamp",
) -> dict:
    """Generate a consolidated process intelligence report."""

    columns = {
        "case_id": case_id,
        "activity": activity,
        "timestamp": timestamp,
    }

    graph = discover_process(data, **columns)
    variants = discover_variants(data, **columns)
    performance = analyze_performance(data, **columns)
    bottlenecks = analyze_bottlenecks(data, **columns)

    return {
        "metadata": {
            "engine": "Open Process Intelligence",
            "schema_version": "1.0",
            "generated_at": datetime.now(UTC).isoformat(),
            "duration_unit": "seconds",
        },
        "overview": {
            "case_count": int(graph.case_count),
            "event_count": int(graph.event_count),
            "activity_count": int(graph.activity_count),
            "variant_count": len(variants),
        },
        "process_graph": {
            "transitions": [
                {
                    "source": source,
                    "target": target,
                    "frequency": int(count),
                }
                for (source, target), count
                in sorted(graph.transitions.items())
            ],
            "start_activities": {
                key: int(value)
                for key, value in graph.start_activities.items()
            },
            "end_activities": {
                key: int(value)
                for key, value in graph.end_activities.items()
            },
        },
        "performance": asdict(performance),
        "variants": [asdict(item) for item in variants],
        "bottlenecks": [asdict(item) for item in bottlenecks],
    }
