from dataclasses import dataclass

import pandas as pd

from opi.core.event_log import prepare_event_log


@dataclass
class ProcessPerformance:
    """Summary of process throughput times in seconds."""

    case_count: int
    mean_seconds: float
    median_seconds: float
    min_seconds: float
    max_seconds: float
    p90_seconds: float
    p95_seconds: float
    total_seconds: float


def analyze_performance(
    data: pd.DataFrame,
    case_id: str = "case_id",
    activity: str = "activity",
    timestamp: str = "event_timestamp",
) -> ProcessPerformance:
    """Calculate elapsed throughput times across process cases."""

    events = prepare_event_log(
        data,
        case_id=case_id,
        activity=activity,
        timestamp=timestamp,
    )

    case_times = events.groupby("case_id")[
        "event_timestamp"
    ].agg(["min", "max"])

    durations = (
        case_times["max"] - case_times["min"]
    ).dt.total_seconds()

    return ProcessPerformance(
        case_count=len(durations),
        mean_seconds=float(durations.mean()),
        median_seconds=float(durations.median()),
        min_seconds=float(durations.min()),
        max_seconds=float(durations.max()),
        p90_seconds=float(durations.quantile(0.90)),
        p95_seconds=float(durations.quantile(0.95)),
        total_seconds=float(durations.sum()),
    )
